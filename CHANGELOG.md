# Changelog

## [0.1.0] - 2026-06-25

### Added
- 7 fixed questions via terminal input (`agent_core.py`)
- Skip-on-`--` (or blank) filtering — done in code, before the model ever
  sees the input. A skipped category cannot reappear in the output.
- Single Gemini formatting call (`formatter.py`) — returns JSON, one key
  per populated section. Tone enforced as factual, no filler.
- Obsidian daily note writer (`obsidian_writer.py`) — creates a new note
  with only populated sections, or appends to an existing note under a
  dated divider without overwriting existing content.
- Test suite covering filtering, markdown rendering, and file write/append
  behavior (no API key required).

### Not included
- Notion integration
- Gemini-driven follow-up questions
- File/screenshot context ingestion
- Web or Telegram interface

See `docs/design-decisions.md` for the planned order (v0.2–v0.6) and why.
