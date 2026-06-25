# Daily Log Agent

Generates a daily Obsidian note from a fixed set of questions, formatted
by Gemini. Replaces manual formatting only — the reflection stays yours.

Current version: v0.1 (terminal interface, Obsidian output only).

## Setup

1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env`, fill in:
   - `GEMINI_API_KEY`
   - `OBSIDIAN_VAULT_PATH` — absolute path to vault root (e.g. `/home/madhav/MADHAV-VAULT`)
3. Load the `.env` file before running (e.g. `export $(cat .env | xargs)`,
   or use `python-dotenv` if preferred — not included by default).
4. Run:
   ```
   python cli.py
   ```

## How it works

1. Asks the 7 fixed questions in the terminal, one at a time.
2. Any answer that is `--` or blank is skipped — that category is dropped
   before it ever reaches Gemini. It will not appear in the note.
3. Remaining answers go to Gemini in a single call, which returns
   formatted text per section as JSON. Tone is enforced as factual and
   concise — no filler.
4. Writes to `01-Daily-Notes/YYYY-MM-DD.md` in the vault:
   - If the note doesn't exist: creates it with frontmatter + only the
     populated sections.
   - If it exists: appends populated sections under a dated divider.
     Existing content is never overwritten.

## Project structure

```
agent_core.py     — question list, skip-filtering (no API/filesystem deps)
formatter.py       — single Gemini call, raw answers -> formatted JSON
obsidian_writer.py — renders sections to markdown, writes/appends to vault
cli.py             — entry point, terminal Q&A loop
tests/             — covers filtering, rendering, file write/append
```

## Testing

```
pip install pytest
python -m pytest tests/
```

Covers filtering and file-writing logic without needing an API key or
real vault. The Gemini call itself (`formatter._call_gemini_raw`) is not
covered — needs a real key to exercise.

## Versions

See `CHANGELOG.md`. Full roadmap and reasoning in `docs/design-decisions.md`.

## Not in v0.1

Notion integration, follow-up questions, file/screenshot context,
web/Telegram interfaces. Planned for v0.2 through v0.6.
