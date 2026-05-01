# Knowledge Base — Vault Conventions

Purpose: Second brain — personal PKM + work operations.
Pattern: Karpathy LLM Wiki (raw → wiki → output, four verbs: clip / compile / query / audit).

## Vault Structure

- `raw/` — source material, clipped articles, research (input zone — immutable after compile)
- `wiki/` — LLM-compiled knowledge base (see Wiki System below)
- `output/` — query results and generated reports
- `templates/` — Templater templates (daily, entity, concept, source, meeting, decision, weekly, wiki-topic-index)
- `Clients/` — one file per client (people / orgs you work with) — use `entity` template
- `Projects/` — one file per project (active work, time-boxed or ongoing)
- `Meetings/` — one file per call/meeting — use `meeting` template
- `Decisions/` — architecture / business / personal decision records — use `decision` template
- `SOPs/` — standard operating procedures (human-primary, LLM assists)
- `daily/` — daily notes (auto-created by Periodic Notes)
- `Weekly/` — weekly reviews (auto-created by Periodic Notes)
- `assets/` — local images (downloaded by Local Images Plus + drag-drop attachments)
- `_Claude/Memory/` — optional, for persistent LLM memory if you wire up a memory CLI (never edit directly)
- `Index.md` — hand-built Dataview dashboard at vault root (pin it)

## Wiki System

You are the librarian of the `wiki/` folder. You write and maintain everything in it.

### Structure
- `wiki/_master-index.md` is the entry point — lists every topic with a one-line description
- Each topic gets its own subfolder: `wiki/<topic>/` with its own `_index.md` listing all articles
- Example: `wiki/ai-agents/_index.md`, `wiki/ai-agents/overview.md`

### Compiling
When the user says "compile" or drops new material in `raw/`:
1. Read each raw file
2. Decide which topic it belongs to (or create a new topic folder)
3. Write a wiki article with key takeaways and `[[wiki links]]` to related concepts
4. Update that topic's `_index.md`
5. Update `wiki/_master-index.md`
6. If a raw file spans multiple topics, create articles in both and cross-link
7. Append to `wiki/log.md`: `## [YYYY-MM-DD] ingest | <title>`

### Querying
When answering questions against the knowledge base:
1. Read `wiki/_master-index.md` first to find the right topic
2. Read that topic's `_index.md` to find relevant articles
3. Read the specific articles (3-4 targeted reads max)
4. Synthesize the answer — optionally file result to `output/`

Synthesis queries: if user says "save this as a wiki article," file it back into the appropriate topic and update all indexes.

### Auditing
When user says "audit" or "lint", review the wiki for:
- Stale articles (>90 days, may need refresh)
- Orphan articles (not linked from any `_index.md`)
- Missing cross-links between related topics
- Inconsistent metadata in frontmatter

## Self-Improvement Loop

Every ~10 sessions, the user may ask Claude to update this file based on actual usage patterns observed in the vault. Watch for:
- New folder conventions that emerged organically
- Workflow shortcuts that became habits
- Templates that need new fields
- Ingestion patterns worth codifying

## Notes

- Files in `raw/` should never be edited after compile — treat as immutable source material
- `_Claude/` (if present) holds Claude's persistent memory — never edit directly with Edit/Write tools, use the dedicated CLI
