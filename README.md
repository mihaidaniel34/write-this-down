# write-this-down

A Codex skill for turning just-solved issues into human-readable markdown notes.

The goal is simple: when you hit the "oh right, that's the fix" moment, you should be able to say `write this down` and preserve the useful context before it disappears.

## What It Saves

Each note is written for a future human reader and includes:

- `Snapshot`
- `Symptoms`
- `Root Cause`
- `Fix`
- `Why It Worked`
- `Prevention`
- `References`

## Files

- `SKILL.md`: Codex skill instructions and trigger guidance
- `agents/openai.yaml`: skill UI metadata
- `scripts/capture_note.py`: script that renders and writes Obsidian-friendly markdown notes

## Default Output Path

By default, notes are written under:

```text
${WRITE_THIS_DOWN_DIR:-~/notes/codex-memory}/solved-issues/YYYY/MM/
```

Override the destination with `WRITE_THIS_DOWN_DIR` or pass `--dir` to the script.

## Example

```bash
python3 scripts/capture_note.py \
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
