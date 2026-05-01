# Plugin Setup

Install via: Settings → Community Plugins → Browse

## Must-Have (install first)

| Plugin | Why |
|--------|-----|
| **Templater** | Powers all templates in `templates/`. Set template folder to `templates/` in settings. |
| **Dataview** | Query frontmatter like a DB — powers dashboards, task views, indexes |
| **Obsidian Git** | Auto-commit vault to GitHub. Set interval to 10-15 min. |
| **Periodic Notes** | Generates daily/weekly notes from templates automatically |
| **Calendar** | Visual nav for daily notes — click a day to open/create |

## High Value

| Plugin | Why |
|--------|-----|
| **Tasks** | Task management with due dates, recurrence, filtering |
| **QuickAdd** | Fast capture — voice note triage, inbox to vault in 2 keystrokes |
| **Natural Language Dates** | Type "next monday" in due dates |
| **Omnisearch** | Full-text search across all notes (better than built-in) |

## For the Karpathy RAG Pattern

| Plugin | Why |
|--------|-----|
| **Obsidian Web Clipper** | Browser extension — clips any web page to `raw/` as clean markdown |
| **Smart Connections** | AI embeddings search — semantic retrieval without leaving vault |

## After Install: Templater Config

Settings → Templater:
- Template folder: `templates`
- Trigger on new file creation: ON
- Enable Automatic Jump to Cursor: ON

## After Install: Periodic Notes Config

Settings → Periodic Notes:
- Daily notes: ON, template: `templates/daily`, folder: `daily`
- Weekly notes: ON, template: `templates/weekly`, folder: `Weekly`

## After Install: Obsidian Git Config

Settings → Obsidian Git:
- Auto pull interval: 5 min
- Auto push interval: 15 min  
- Commit message: `vault: auto-save {{date}}`
