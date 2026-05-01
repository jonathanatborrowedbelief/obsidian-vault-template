#!/usr/bin/env python3
"""
Import an Anthropic Claude data export ZIP into the Obsidian vault.

Anthropic export ZIP usually contains:
  - conversations.json     all chat threads
  - projects.json          project metadata + system prompts
  - users.json             account info (skipped — not useful in vault)
  - memories.json          (only if memory feature enabled)
  - data/<files>           uploaded attachments referenced by chats

Run from the vault root:
    python3 scripts/import_claude_export.py /path/to/data-export.zip

Output:
    raw/claude-export/conversations/<YYYY-MM-DD>-<slug>.md
    raw/claude-export/projects/<project-slug>/_project.md
    raw/claude-export/projects/<project-slug>/<YYYY-MM-DD>-<slug>.md
    raw/claude-export/memory/memories.md
    raw/claude-export/_index.md           (rollup index of everything imported)

Idempotent — re-running skips files that already exist (by UUID in frontmatter).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict


SLUG_MAX = 60


def slugify(text: str, max_len: int = SLUG_MAX) -> str:
    if not text:
        return "untitled"
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s\-]", "", text)
    text = re.sub(r"\s+", "-", text).strip("-")
    text = re.sub(r"-+", "-", text)
    return (text or "untitled")[:max_len].strip("-")


def parse_iso(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        s = s.replace("Z", "+00:00")
        return datetime.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def fmt_date(dt: datetime | None, fmt: str = "%Y-%m-%d") -> str:
    if dt is None:
        return "unknown"
    return dt.strftime(fmt)


def yaml_escape(s: str) -> str:
    if not s:
        return '""'
    if any(c in s for c in ":\"'\n#&*!|>%@`"):
        s = s.replace('"', '\\"')
        return f'"{s}"'
    return s


def message_text(msg: dict) -> str:
    """Extract text content from a chat_message, handling content blocks."""
    parts: list[str] = []

    # Newer export format: content is a list of blocks
    content = msg.get("content")
    if isinstance(content, list):
        for block in content:
            if not isinstance(block, dict):
                continue
            btype = block.get("type")
            if btype == "text":
                parts.append(block.get("text", ""))
            elif btype == "tool_use":
                tool = block.get("name", "tool")
                inp = block.get("input", {})
                parts.append(f"\n```tool_use ({tool})\n{json.dumps(inp, indent=2)[:2000]}\n```\n")
            elif btype == "tool_result":
                out = block.get("content", "")
                if isinstance(out, list):
                    out = "\n".join(b.get("text", "") for b in out if isinstance(b, dict))
                parts.append(f"\n```tool_result\n{str(out)[:2000]}\n```\n")
            elif btype == "thinking":
                # Skip extended thinking — usually noisy
                continue
            else:
                # Unknown block type — keep raw text if any
                if block.get("text"):
                    parts.append(block["text"])

    # Older / fallback format: flat text field
    if not parts:
        text = msg.get("text", "") or msg.get("body", "")
        if text:
            parts.append(text)

    return "\n".join(p for p in parts if p).strip()


def conversation_to_markdown(conv: dict, project_name: str | None = None) -> tuple[str, str, datetime | None]:
    """
    Returns (filename, markdown_body, created_dt).
    """
    name = (conv.get("name") or conv.get("title") or "Untitled conversation").strip()
    uuid = conv.get("uuid") or conv.get("id") or ""
    created = parse_iso(conv.get("created_at"))
    updated = parse_iso(conv.get("updated_at"))

    msgs = conv.get("chat_messages") or conv.get("messages") or []

    date_prefix = fmt_date(created)
    slug = slugify(name)
    fname = f"{date_prefix}-{slug}.md"

    fm = [
        "---",
        f"type: claude-conversation",
        f"uuid: {uuid}",
        f"title: {yaml_escape(name)}",
        f"created: {fmt_date(created, '%Y-%m-%dT%H:%M:%S')}",
        f"updated: {fmt_date(updated, '%Y-%m-%dT%H:%M:%S')}",
        f"message_count: {len(msgs)}",
    ]
    if project_name:
        fm.append(f"project: {yaml_escape(project_name)}")
    fm.append("source: claude-export")
    fm.append("tags: [claude, conversation, raw]")
    fm.append("---")

    body = ["\n".join(fm), "", f"# {name}", ""]

    for i, m in enumerate(msgs):
        sender = (m.get("sender") or m.get("role") or "?").lower()
        ts = parse_iso(m.get("created_at"))
        ts_str = fmt_date(ts, "%Y-%m-%d %H:%M") if ts else ""
        text = message_text(m)
        if not text:
            continue
        if sender in ("human", "user"):
            heading = f"## You{f' · {ts_str}' if ts_str else ''}"
        elif sender in ("assistant", "claude"):
            heading = f"## Claude{f' · {ts_str}' if ts_str else ''}"
        else:
            heading = f"## {sender}{f' · {ts_str}' if ts_str else ''}"
        body.append(heading)
        body.append("")
        body.append(text)
        body.append("")

        # Attachments / files
        atts = m.get("attachments") or []
        files = m.get("files") or []
        if atts or files:
            body.append("**Attachments:**")
            for a in atts:
                fn = a.get("file_name") or a.get("name") or "?"
                size = a.get("file_size", "")
                body.append(f"- {fn} {f'({size}b)' if size else ''}")
            for f in files:
                fn = f.get("file_name") or f.get("name") or "?"
                body.append(f"- {fn}")
            body.append("")

    return fname, "\n".join(body), created


def project_to_markdown(proj: dict) -> tuple[str, str]:
    name = (proj.get("name") or "Untitled project").strip()
    uuid = proj.get("uuid") or ""
    desc = proj.get("description", "")
    prompt = proj.get("prompt_template") or proj.get("system_prompt") or ""
    created = parse_iso(proj.get("created_at"))
    updated = parse_iso(proj.get("updated_at"))

    fm = [
        "---",
        "type: claude-project",
        f"uuid: {uuid}",
        f"title: {yaml_escape(name)}",
        f"created: {fmt_date(created, '%Y-%m-%dT%H:%M:%S')}",
        f"updated: {fmt_date(updated, '%Y-%m-%dT%H:%M:%S')}",
        "source: claude-export",
        "tags: [claude, project, raw]",
        "---",
    ]
    body = ["\n".join(fm), "", f"# {name}", ""]
    if desc:
        body += ["## Description", "", desc, ""]
    if prompt:
        body += ["## System Prompt / Project Instructions", "", "```", prompt, "```", ""]

    docs = proj.get("docs") or proj.get("project_docs") or []
    if docs:
        body += ["## Project Files", ""]
        for d in docs:
            dn = d.get("filename") or d.get("name") or "?"
            dc = d.get("content", "") or d.get("data", "")
            body += [f"### {dn}", ""]
            if dc:
                body += ["```", str(dc)[:5000], "```", ""]
            else:
                body += ["*(content not exported)*", ""]

    return f"_project.md", "\n".join(body)


def write_if_new(path: Path, content: str, force: bool) -> bool:
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def import_export(zip_path: Path, vault_root: Path, force: bool) -> dict:
    out_root = vault_root / "raw" / "claude-export"
    conv_dir = out_root / "conversations"
    proj_dir = out_root / "projects"
    mem_dir = out_root / "memory"
    files_dir = out_root / "files"

    conv_dir.mkdir(parents=True, exist_ok=True)
    proj_dir.mkdir(parents=True, exist_ok=True)
    mem_dir.mkdir(parents=True, exist_ok=True)

    stats = defaultdict(int)
    project_index: dict[str, str] = {}  # uuid -> name
    project_conv_files: dict[str, list[str]] = defaultdict(list)
    standalone_conv_files: list[str] = []

    extract_dir = vault_root / ".tmp" / "claude_export"
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(extract_dir)

    # Find each JSON regardless of nesting
    def find_json(name: str) -> Path | None:
        hits = list(extract_dir.rglob(name))
        return hits[0] if hits else None

    projects_json = find_json("projects.json")
    convs_json = find_json("conversations.json")
    memories_json = find_json("memories.json")
    users_json = find_json("users.json")  # noqa: F841 (we ignore it)

    # ---- projects ----
    if projects_json:
        try:
            projects = json.loads(projects_json.read_text())
        except json.JSONDecodeError:
            projects = []
        if not isinstance(projects, list):
            projects = projects.get("projects", []) if isinstance(projects, dict) else []

        for p in projects:
            uuid = p.get("uuid") or p.get("id") or ""
            name = p.get("name") or "Untitled project"
            project_index[uuid] = name
            slug = slugify(name)
            target = proj_dir / slug
            target.mkdir(parents=True, exist_ok=True)
            fname, body = project_to_markdown(p)
            if write_if_new(target / fname, body, force):
                stats["projects"] += 1
            # Inline conversations attached directly to project
            for conv in (p.get("conversations") or []):
                cf, cbody, _cd = conversation_to_markdown(conv, project_name=name)
                if write_if_new(target / cf, cbody, force):
                    stats["project_conversations"] += 1
                project_conv_files[uuid].append(f"projects/{slug}/{cf}")

    # ---- conversations ----
    if convs_json:
        try:
            convs = json.loads(convs_json.read_text())
        except json.JSONDecodeError:
            convs = []
        if not isinstance(convs, list):
            convs = convs.get("conversations", []) if isinstance(convs, dict) else []

        for c in convs:
            puuid = c.get("project_uuid") or c.get("project_id") or ""
            pname = project_index.get(puuid)
            if pname:
                slug = slugify(pname)
                target = proj_dir / slug
                target.mkdir(parents=True, exist_ok=True)
                cf, cbody, _ = conversation_to_markdown(c, project_name=pname)
                if write_if_new(target / cf, cbody, force):
                    stats["project_conversations"] += 1
                project_conv_files[puuid].append(f"projects/{slug}/{cf}")
            else:
                cf, cbody, _ = conversation_to_markdown(c)
                if write_if_new(conv_dir / cf, cbody, force):
                    stats["conversations"] += 1
                standalone_conv_files.append(f"conversations/{cf}")

    # ---- memories ----
    if memories_json:
        try:
            memories = json.loads(memories_json.read_text())
        except json.JSONDecodeError:
            memories = []
        if isinstance(memories, dict):
            memories = memories.get("memories", [])

        if memories:
            lines = ["---", "type: claude-memory", "source: claude-export",
                     f"count: {len(memories)}", "tags: [claude, memory, raw]", "---", "",
                     "# Claude Memory Export", ""]
            for m in memories:
                if isinstance(m, dict):
                    text = m.get("text") or m.get("content") or json.dumps(m)
                    cat = m.get("category", "")
                    cat_tag = f" *[{cat}]*" if cat else ""
                    lines.append(f"- {text}{cat_tag}")
                else:
                    lines.append(f"- {m}")
            if write_if_new(mem_dir / "memories.md", "\n".join(lines), force):
                stats["memories"] = len(memories)

    # ---- copy any non-JSON files (uploads) ----
    for src in extract_dir.rglob("*"):
        if not src.is_file():
            continue
        if src.suffix.lower() == ".json":
            continue
        rel = src.relative_to(extract_dir)
        dest = files_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or force:
            shutil.copy2(src, dest)
            stats["files"] += 1

    # ---- index ----
    idx = ["---", "type: claude-export-index", "source: claude-export",
           f"imported_at: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
           "tags: [claude, index]", "---", "",
           "# Claude Export — Import Index", "",
           f"- Conversations (standalone): {len(standalone_conv_files)}",
           f"- Projects: {len(project_index)}",
           f"- Project conversations: {sum(len(v) for v in project_conv_files.values())}",
           f"- Memories: {stats.get('memories', 0)}",
           f"- Files copied: {stats.get('files', 0)}",
           "",
           "## Projects", ""]

    for puuid, pname in project_index.items():
        slug = slugify(pname)
        idx.append(f"### [[raw/claude-export/projects/{slug}/_project|{pname}]]")
        idx.append("")
        for f in project_conv_files.get(puuid, []):
            idx.append(f"- [[raw/claude-export/{f.replace('.md','')}|{Path(f).stem}]]")
        idx.append("")

    if standalone_conv_files:
        idx += ["## Standalone Conversations", ""]
        for f in standalone_conv_files:
            idx.append(f"- [[raw/claude-export/{f.replace('.md','')}|{Path(f).stem}]]")
        idx.append("")

    (out_root / "_index.md").write_text("\n".join(idx), encoding="utf-8")

    # cleanup tmp
    shutil.rmtree(extract_dir, ignore_errors=True)

    return dict(stats)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip_path", type=Path, help="Path to Anthropic data export ZIP")
    ap.add_argument("--vault", type=Path, default=Path.cwd(),
                    help="Vault root (defaults to current directory)")
    ap.add_argument("--force", action="store_true",
                    help="Overwrite files that already exist")
    args = ap.parse_args()

    if not args.zip_path.exists():
        print(f"❌ Not found: {args.zip_path}", file=sys.stderr)
        return 1

    vault = args.vault.resolve()
    if not (vault / ".obsidian").exists():
        print(f"⚠ {vault} does not look like an Obsidian vault (no .obsidian/). Continuing anyway.")

    print(f"→ Vault: {vault}")
    print(f"→ Export: {args.zip_path}")
    print()

    try:
        stats = import_export(args.zip_path, vault, args.force)
    except zipfile.BadZipFile:
        print("❌ Not a valid ZIP file. Make sure it's the Anthropic data export.", file=sys.stderr)
        return 2

    print()
    print("━━━ Import complete ━━━")
    for k, v in stats.items():
        print(f"  {k:>22}: {v}")
    print()
    print(f"→ Output: {vault / 'raw' / 'claude-export'}")
    print(f"→ Index : {vault / 'raw' / 'claude-export' / '_index.md'}")
    print()
    print("Next: open the vault in Claude Code and run a compile pass.")
    print("  cd <vault> && claude")
    print('  > Read raw/claude-export/_index.md, then compile every conversation')
    print('    into wiki/ — group by topic, link related items, summarize each,')
    print('    and update wiki/_master-index.md.')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
