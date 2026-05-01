---
type: dashboard
tags: [index]
---

# Vault Dashboard

> Hand-built dashboard. Replace any section with Dataview queries when you have content.

## Today

```dataview
LIST
FROM "daily"
WHERE file.day = date(today)
```

## This Week's Work

```dataview
TABLE status, client AS "Client"
FROM "Projects"
WHERE status = "active"
SORT file.mtime DESC
```

## Recent Meetings (last 30 days)

```dataview
LIST
FROM "Meetings"
WHERE file.cday >= date(today) - dur(30 days)
SORT file.cday DESC
```

## Active Clients

```dataview
LIST
FROM "Clients"
WHERE status = "active"
```

## Open Decisions

```dataview
LIST
FROM "Decisions"
WHERE status = "proposed"
```

## Recent Wiki Activity

```dataview
LIST
FROM "wiki"
SORT file.mtime DESC
LIMIT 10
```

---

*Tip: Pin this file (right-click → Pin) so it's always one tab away.*
