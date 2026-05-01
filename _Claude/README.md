# _Claude/

Optional. Holds Claude's persistent memory if you wire up a memory CLI.

## Memory/

Two files maintained by a CLI tool (NOT by Edit/Write):
- `facts.md` — factual statements (preferences, configs, relationships)
- `patterns.md` — behavioral tuning (how to collaborate, what to avoid)

The CLI maintains YAML structure and SHA1 dedup — direct edits corrupt the index.

## How to enable

Skip this if you don't use Claude Code. Otherwise, you can install a small Python CLI like `claude_memory.py` (search for one or roll your own) and point it at `_Claude/Memory/facts.md` + `_Claude/Memory/patterns.md`.

Pattern (any tool you use should follow this):
```bash
claude-memory add "<fact>" --category facts|patterns --tags a,b
claude-memory search "<query>"
claude-memory list
```

If you don't use Claude or any LLM agent, delete this folder — it's optional.
