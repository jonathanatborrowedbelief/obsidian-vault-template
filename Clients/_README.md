# Clients

One file per client: `<client-slug>.md`

Use the `entity` template (Cmd+P → "Templater: Open Insert Template Modal" → entity).

Recommended frontmatter:

```yaml
---
type: client
status: active   # active | paused | churned | prospect
since: 2026-01-15
website:
contact:
notes:
tags: [client]
---
```

Body sections:
- Overview / who they are
- Active projects (link to `Projects/<project>.md`)
- Key contacts
- Decisions affecting them (link to `Decisions/`)
- Recent meetings (link to `Meetings/`)

Use `[[wiki-links]]` aggressively — graph view will show client → project → meeting connections.
