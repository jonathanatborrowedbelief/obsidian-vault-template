# Claude Export → Vault — Full Guide

Merge your Anthropic Claude history (conversations, projects, memory) into this vault as a searchable, cross-linked second brain.

## Step 1: Request the data export from Anthropic

1. Go to [claude.ai](https://claude.ai)
2. Click your avatar (top right) → **Settings**
3. **Privacy** → **Export data**
4. Confirm the request
5. Wait for the email with the download link (minutes to a few hours)
6. Download the `.zip` — usually named `data-export-YYYY-MM-DD.zip`

The ZIP contains:
- `conversations.json` — every chat thread you've ever had
- `projects.json` — project metadata + system prompts + project files
- `memories.json` — your Claude memories (if your account has the memory feature)
- `users.json` — account meta (we ignore this)
- `data/` or similar — uploaded attachments

## Step 2: Import into the vault

From the vault root (e.g. `~/Obsidian`):

```bash
python3 scripts/import_claude_export.py ~/Downloads/data-export-2026-05-01.zip
```

What happens:
- Conversations attached to a project → `raw/claude-export/projects/<project-slug>/<date>-<title>.md`
- Standalone conversations → `raw/claude-export/conversations/<date>-<title>.md`
- Project metadata + system prompts → `raw/claude-export/projects/<project-slug>/_project.md`
- Memories → `raw/claude-export/memory/memories.md`
- Attachments → `raw/claude-export/files/`
- Index of everything → `raw/claude-export/_index.md`

The script is idempotent — re-run safely. Use `--force` to overwrite existing files (e.g. after Anthropic adds new fields to the export format).

Each markdown file has a YAML frontmatter block with `uuid`, `created`, `tags: [claude, conversation, raw]` so Dataview queries can find them.

## Step 3: Compile via Claude Code

This is where it becomes a knowledge base instead of just an archive.

```bash
cd ~/Obsidian
claude
```

In the Claude Code session, paste this prompt:

```
Read raw/claude-export/_index.md to see what was imported.

Now compile this corpus into the wiki, in batches:

1. Pick the top 10 most substantive conversations (longest message_count or
   highest-signal titles). Skip throwaway ones.

2. For each, read the file in raw/claude-export/, identify the dominant topic,
   and create or update a wiki article at:
   wiki/<topic>/<conversation-slug>.md

   The wiki article is a summary, NOT the full conversation. Capture:
     - 1-line frontmatter description
     - "Source: [[raw/claude-export/conversations/<file>|original]]"
     - Key questions explored
     - Conclusions or working code patterns
     - 3-5 [[wiki-links]] to related concepts (create stubs if needed)

3. After each batch, append a line to wiki/log.md:
     ## [YYYY-MM-DD] ingest | <count> conversations from claude-export

4. Update wiki/_master-index.md with any new topic folders.

5. Stop after 10 conversations. Report: which topic folders were created,
   what's left to compile, and any patterns you noticed across conversations
   (recurring questions, evolving thinking on a topic).

Do NOT modify files in raw/ — those are immutable source material.
```

Run that prompt. When Claude finishes the first batch of 10, repeat with "do the next 10" until the corpus is compiled. Big exports may take several sessions — that's fine.

### Memory + projects pass

After conversations are compiled, run:

```
Read raw/claude-export/memory/memories.md and
raw/claude-export/projects/*/_project.md.

For each project, create a wiki page at wiki/projects/<slug>.md with the
system prompt, what it was used for, and links to all conversations under it.

For memories, group them by theme and create wiki/<theme>/memory-<slug>.md
articles that summarize the recurring patterns. Cross-link with related
conversation summaries.
```

## Step 4: Querying

Once compiled, the vault becomes searchable three ways:

1. **Dataview** (already installed) — query frontmatter:
   ```dataview
   TABLE created, message_count
   FROM "raw/claude-export"
   WHERE contains(tags, "claude")
   SORT created DESC
   LIMIT 20
   ```

2. **Smart Connections** (already installed) — semantic search via embeddings.
   Open any wiki article → right panel → see semantically related conversations
   from across your entire Claude history.

3. **Claude Code** — natural language. From inside the vault:
   ```
   What did I learn about [topic] in my old Claude conversations?
   Find every conversation where I built [thing].
   Summarize how my thinking on [topic] evolved over time.
   ```

   Claude reads the wiki summaries first, then drills into raw/ files only when
   needed.

## Tips

- The first compile pass takes the longest. Subsequent re-imports (if Anthropic
  adds new exported fields) just touch new files.
- Smart Connections needs to re-index after the import — first vault open after
  importing will be slow as it embeds new files. Let it run.
- Big conversations (>500 messages) may bloat your wiki pages if Claude tries to
  summarize all of them. Add to the prompt: "if a conversation is >100 messages,
  summarize per major thread shift, not turn-by-turn."
- Don't compile sensitive conversations to wiki — Smart Connections + Git push
  will sync them. Move those to a `private/` folder that's in `.gitignore` if
  you back up via GitHub.

## Troubleshooting

**"Not a valid ZIP file"** — Anthropic emails sometimes send links to a download
page rather than the file directly. Click the link, download from the page.

**Empty `raw/claude-export/conversations/` after import** — older export format.
Open `conversations.json` and check the schema. The script handles both newer
(`content` array) and older (`text` field) formats; if neither matches, paste
the JSON schema and I'll update the parser.

**Files not loading on Smart Connections** — restart Obsidian after the import,
let it index from scratch.
