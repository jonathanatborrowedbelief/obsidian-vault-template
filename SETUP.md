# Obsidian Vault Setup

Karpathy LLM Wiki pattern + auto-backup + daily notes + Templater. Replicates a working vault in ~10 minutes.

## What You Get

- Pre-configured Obsidian vault with 11 community plugins ready
- Templater folder templates wired to `daily/` + `Weekly/`
- Periodic Notes set up for daily + weekly notes
- Local Images Plus → `assets/` for clipped images
- Drag-drop attachments → `assets/` (core Obsidian setting)
- Obsidian Git → auto-commit every 15min, auto-pull every 5min
- 8 starter templates (daily, weekly, entity, concept, source, meeting, decision, wiki-topic-index)
- Karpathy wiki scaffolding (`wiki/`, `raw/`, `output/`)
- `CLAUDE.md` — instructions for Claude Code / any LLM agent operating on the vault

## Prerequisites

- macOS, Linux, or Windows
- [Obsidian](https://obsidian.md) installed
- `git` installed
- (Optional) GitHub account for vault backup
- (Optional) `gh` CLI for one-command repo creation

## Setup Steps

### Fast path — automated bootstrap (recommended)

```bash
git clone https://github.com/jonathanatborrowedbelief/obsidian-vault-template.git ~/Obsidian
cd ~/Obsidian
git remote remove origin
bash bootstrap.sh --create-repo my-obsidian-vault
```

`bootstrap.sh` will:
1. Download the latest release of all 11 community plugins from GitHub directly into `.obsidian/plugins/`
2. (Optional, with `--create-repo NAME`) Create a private GitHub repo via `gh` CLI and push
3. Print verification steps

Requires: `curl`, `unzip`, `jq` (`brew install jq` if missing) and optionally `gh` (`brew install gh && gh auth login`).

After it runs, just open Obsidian → "Open folder as vault" → `~/Obsidian/`. Plugins load automatically — pre-written configs in `.obsidian/plugins/*/data.json` already match what we use.

### Manual path

If the bootstrap fails or you'd rather click through Obsidian's UI:

### 1. Clone this template

```bash
# Clone into your preferred location
git clone https://github.com/jonathanatborrowedbelief/obsidian-vault-template.git ~/Obsidian
cd ~/Obsidian

# Disconnect from this template — you'll set up your own remote next
git remote remove origin
```

### 2. Open in Obsidian

1. Launch Obsidian
2. **Open folder as vault** → pick `~/Obsidian/`
3. Trust author → Yes
4. Enable community plugins when prompted

### 3. Install community plugins

Settings → Community plugins → Browse — install + enable each:

1. **Templater**
2. **Periodic Notes**
3. **Local Images Plus**
4. **Git** (by Vinzent — the plugin shows as "Git" in the store)
5. **Dataview**
6. **Calendar**
7. **Tasks**
8. **QuickAdd**
9. **Natural Language Dates**
10. **Omnisearch**
11. **Smart Connections**

Plugin configs are pre-written in `.obsidian/plugins/*/data.json` so they'll activate as configured. **Quit Obsidian once after enabling each plugin** — the configs survive plugin install but get overwritten if Obsidian saves first. After all plugins enabled, restart Obsidian and the configs should match.

### 4. Set up your own GitHub backup (optional but recommended)

```bash
cd ~/Obsidian

# Make sure git user is set
git config user.name "Your Name"
git config user.email "you@example.com"

# Create your own private repo (using gh CLI)
gh repo create my-obsidian-vault --private --source=. --remote=origin --push
```

If no `gh` CLI: create the private repo on github.com, then:
```bash
git remote add origin git@github.com:YOUR-USER/my-obsidian-vault.git
git branch -M main
git push -u origin main
```

The Git plugin (`obsidian-git`) is pre-configured to push every 15 min + pull every 5 min, commit message `vault: auto-save {{date}}`.

### 5. Web Clipper browser extension (manual)

Plugin configs can't reach into your browser. Manual step:

1. Install **Obsidian Web Clipper** in Chrome / Firefox / Safari
2. Open extension settings
3. Vault: name of your vault (default `Obsidian`)
4. Note location: `raw`

### 6. Verify

In Obsidian:
- `Cmd+P` → "Periodic Notes: Open daily note" → `daily/YYYY-MM-DD.md` created with template processed
- Drag any image into a note → file lands in `~/Obsidian/assets/`
- Check status bar — Git plugin icon should be visible
- `Cmd+P` → "Git: Commit-and-sync" → commit pushes to your remote

## Folder Layout

```
~/Obsidian/
├── CLAUDE.md              # Vault operating instructions for Claude / LLM agents
├── PLUGINS.md             # Plugin install guide
├── SETUP.md               # This file
├── README.md
├── Index.md               # Vault dashboard (Dataview queries — pin this)
├── .gitignore
├── .obsidian/             # Obsidian config (mostly tracked)
│   ├── app.json           # attachmentFolderPath = assets
│   ├── community-plugins.json
│   ├── core-plugins.json
│   └── plugins/           # plugin data.json files (pre-configured)
├── templates/             # Templater templates
│   ├── daily.md
│   ├── weekly.md
│   ├── entity.md
│   ├── concept.md
│   ├── source.md
│   ├── meeting.md
│   ├── decision.md
│   └── wiki-topic-index.md
├── Clients/               # one file per client (use entity template)
├── Projects/              # one file per project
├── Meetings/              # one file per call (use meeting template)
├── Decisions/             # decision records (use decision template)
├── SOPs/                  # standard operating procedures
├── raw/                   # input zone — clipped articles, research (immutable after compile)
├── wiki/                  # LLM-compiled knowledge base
│   ├── _master-index.md   # entry point
│   ├── log.md             # append-only op log
│   ├── entities/
│   ├── concepts/
│   ├── sources/
│   └── synthesis/
├── output/                # query results
├── assets/                # images
├── daily/                 # daily notes (auto)
├── Weekly/                # weekly notes (auto)
└── _Claude/               # optional — persistent LLM memory (if using a memory CLI)
    └── Memory/
```

Each `Clients/`, `Projects/`, `Meetings/`, `Decisions/` folder has its own `_README.md` explaining the convention for that folder.

## Plugin Config Reference

Pre-applied — you don't need to touch these unless customizing:

| Plugin | Key settings |
|---|---|
| **Templater** | template folder = `templates`, trigger on new file = ON, folder templates: `daily/` → `templates/daily.md`, `Weekly/` → `templates/weekly.md` |
| **Periodic Notes** | daily = `YYYY-MM-DD` in `daily/`, weekly = `gggg-[W]ww` in `Weekly/`, template field CLEARED (Templater handles) |
| **Local Images Plus** | `saveAttE: customFolder`, `mediaRootDir: assets` |
| **Git** | push 15min, pull 5min, msg `vault: auto-save {{date}}` |
| **Core attachment** | `attachmentFolderPath: assets` (in `.obsidian/app.json`) |

## Why Periodic Notes Template Field Is Empty

Periodic Notes uses Obsidian's CORE template engine, which can't process Templater syntax (`<% tp.date.now %>`). The fix: clear Periodic Notes' template field, then add Templater folder templates so Templater intercepts file creation in `daily/` and `Weekly/` and processes the syntax. This is already configured.

## Troubleshooting

**"No results found" when running `Periodic Notes: Open daily note`** — Periodic Notes plugin not enabled. Settings → Community plugins → toggle on. Same for Templater.

**Daily note opens with raw `<% tp.date.now %>` text** — Templater not running on the file. Check Templater settings → Folder Templates → `daily` is mapped to `templates/daily.md`.

**Image drag-drop lands in vault root, not `assets/`** — `.obsidian/app.json` not loaded. Quit Obsidian, verify `attachmentFolderPath: assets` in `app.json`, restart.

**Git plugin asks for credentials repeatedly** — Set up SSH key for GitHub, or use HTTPS with a credential helper. The included `obsidian_askpass.sh` (in plugin dir) handles HTTPS creds on macOS.

## Credits

Vault pattern adapted from [Andrej Karpathy's LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).
