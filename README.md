# Obsidian Vault Template

Pre-configured Obsidian vault: Karpathy LLM Wiki pattern + auto-backup + daily notes + Templater + 11 plugins ready to install.

**See [SETUP.md](./SETUP.md) for full install instructions.**

## Quick start

```bash
git clone https://github.com/YOUR-USER/obsidian-vault-template.git ~/Obsidian
cd ~/Obsidian && git remote remove origin
# Open ~/Obsidian as a vault in Obsidian, install plugins from PLUGINS.md, hook up your own GitHub remote.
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
