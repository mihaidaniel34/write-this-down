---
name: write-this-down
description: Capture recently solved issues as human-readable markdown notes for later retrieval in Obsidian or any notes app. Use when the user says things like "write this down", "save this", "make a note", "we solved it", or clearly wants to preserve the fix, root cause, and context of a bug or workflow without spending time drafting documentation manually.
---

# Write This Down

## Overview

Turn a just-solved problem into a durable note for a future human reader.
Write for the user's later self after context switching, not for another model.

## Workflow

1. Reconstruct the issue from the current conversation, commands, diffs, and files.
2. Extract the parts that matter later:
   - What looked broken
   - What the actual cause was
   - What fixed it
   - Why that fix worked
   - What search terms or references would help find it again
3. Prefer blunt, concrete language over polished prose.
4. Preserve enough context to avoid re-deriving the solution, but do not dump raw logs unless a specific line matters.
5. Save the note with [`scripts/capture_note.py`](./scripts/capture_note.py).

## Note Standard

Every saved note must optimize for fast human recall.

Keep the note grounded in these sections:

- `Snapshot`: 2-4 sentences saying what happened and what the fix was.
- `Symptoms`: What the user saw.
- `Root Cause`: What actually caused the problem.
- `Fix`: What changed.
- `Why It Worked`: The mechanism, not just the outcome.
- `Prevention`: A future guardrail, heuristic, or check.
- `References`: Only paths, commits, URLs, commands, or snippets worth finding again.

Do not write generic diary entries like "we updated some code and it now works."
Do not write for an LLM. Avoid meta commentary about prompting, context windows, or agent behavior unless that was the real issue.

## Capture Command

Use the script with explicit fields. Add `--reference` and `--tag` multiple times as needed.

```bash
python3 ~/.codex/skills/write-this-down/scripts/capture_note.py \
  --title "Vite dev server ignored env override" \
  --summary "The app kept reading the default API URL because the override lived in a shell file Vite never loaded. The fix was to move the value into the expected env source and restart the dev server." \
  --symptoms "Changing the value in .zshrc had no effect in the frontend; network requests still targeted the old host." \
  --root-cause "The frontend reads build-time env variables from Vite env files, not from interactive shell startup files during browser execution." \
  --fix "Move the override into .env.local, keep the VITE_ prefix, and restart Vite." \
  --why-it-worked "Vite injects only prefixed variables from its env loading pipeline at startup, so putting the value there aligned the config with the framework's actual resolution path." \
  --prevention "When env changes do nothing, check who owns resolution first: shell, process manager, bundler, or runtime." \
  --reference "/absolute/path/to/.env.local" \
  --reference "pnpm dev" \
  --tag vite \
  --tag env \
  --tag frontend \
  --repo "portfolio-sh"
```

By default, notes are saved under `${WRITE_THIS_DOWN_DIR:-~/notes/codex-memory}` in:

```text
solved-issues/YYYY/MM/YYYY-MM-DD-note-title.md
```

Override the destination with `WRITE_THIS_DOWN_DIR` or `--dir` when the user has a specific Obsidian vault path.

## Heuristics

- Prefer retrieval value over completeness.
- Include the wrong assumption if that mistake is likely to happen again.
- Include exact filenames, commands, env vars, or selectors when they mattered.
- Strip filler and timelines that do not help future debugging.
- Keep tags short and search-friendly.
- Use repo or project names when known.

## Resource

### scripts/

- [`scripts/capture_note.py`](./scripts/capture_note.py): Render and save an Obsidian-friendly solved-issue note with frontmatter and stable section headings.
