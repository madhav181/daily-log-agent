"""
v0.1 entry point. Run: python cli.py

Requires environment variables:
  GEMINI_API_KEY        — your Gemini API key
  OBSIDIAN_VAULT_PATH   — absolute path to your Obsidian vault root
"""

import datetime
import os
import sys

from agent_core import QUESTIONS, filter_answers
from formatter import format_log
from obsidian_writer import write_daily_note


def ask_questions() -> dict:
    print("Daily Log Agent — v0.1")
    print(f"Answer '{'--'}' (or just press Enter) to skip a question.\n")

    raw_answers = {}
    for q in QUESTIONS:
        answer = input(f"{q['prompt']} ")
        raw_answers[q["key"]] = answer
    return raw_answers


def main():
    vault_path = os.environ.get("OBSIDIAN_VAULT_PATH")
    if not vault_path:
        print("ERROR: OBSIDIAN_VAULT_PATH not set in environment.", file=sys.stderr)
        sys.exit(1)

    raw_answers = ask_questions()
    filtered = filter_answers(raw_answers)

    if not filtered:
        print("\nEverything skipped — nothing to write today.")
        return

    print("\nFormatting...")
    sections = format_log(filtered)

    if not sections:
        print("Gemini returned no sections — nothing written.")
        return

    today = datetime.date.today()
    note_path = write_daily_note(vault_path, today, sections)

    print(f"\nDaily note updated: {note_path}")


if __name__ == "__main__":
    main()
