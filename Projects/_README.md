# Projects

One file per project. Naming: `<YYYY-MM-DD>-<slug>.md` for time-boxed projects, or `<slug>.md` for ongoing.

Recommended frontmatter:

```yaml
---
type: project
status: active   # planning | active | blocked | shipped | archived
client: [[Clients/CLIENT-SLUG]]
started: 2026-05-01
target:
tags: [project]
---
```

Body sections:
- Goal (one sentence)
- Open tasks (use `- [ ]` checkboxes — Tasks plugin will pick them up)
- Decisions (link to `Decisions/`)
- Updates (append-only log, newest at top)
- Resources / refs (link to `wiki/` or `raw/`)
