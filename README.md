# Obsidian Vault Template

Pre-configured Obsidian vault: Karpathy LLM Wiki pattern + auto-backup + daily notes + Templater + 11 plugins ready to install.

**See [SETUP.md](./SETUP.md) for full install instructions.**

## Quick start

```bash
git clone https://github.com/jonathanatborrowedbelief/obsidian-vault-template.git ~/Obsidian
cd ~/Obsidian && git remote remove origin
bash bootstrap.sh --create-repo my-obsidian-vault
```

`bootstrap.sh` downloads the latest release of all 11 plugins directly from GitHub, wires up your private backup repo, and prints verification steps. Then open `~/Obsidian/` as a vault in Obsidian — plugins load automatically.

Requires `curl`, `unzip`, `jq`, and optionally `gh` for the repo creation step.

Manual install path also documented in [SETUP.md](./SETUP.md).

## Importing your Claude history

Merge all your Anthropic Claude conversations, projects, and memories into the vault as a searchable second brain — see [scripts/CLAUDE_IMPORT_GUIDE.md](./scripts/CLAUDE_IMPORT_GUIDE.md).

Quick version:
```bash
# Request export from claude.ai → Settings → Privacy → Export data
# When email arrives, download the ZIP, then:
python3 scripts/import_claude_export.py ~/Downloads/data-export-YYYY-MM-DD.zip
# Then open the vault in Claude Code and run the compile prompt from the guide.
```

## What's in the box

- 11 community plugins pre-configured (Templater, Periodic Notes, Git, Local Images Plus, Dataview, Calendar, Tasks, QuickAdd, NLD, Omnisearch, Smart Connections)
- 8 Templater templates (daily, weekly, entity, concept, source, meeting, decision, wiki-topic-index)
- Karpathy `wiki/` scaffolding (raw → wiki → output)
- `CLAUDE.md` — instructions for Claude Code or any LLM agent operating on the vault
- Auto-backup to GitHub via the Git plugin (15min push, 5min pull)
- Drag-drop images → `assets/`

Pattern: **clip / compile / query / audit** four-verb workflow.

## License

MIT — fork it, modify it, ship it.
