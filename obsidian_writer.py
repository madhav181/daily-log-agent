"""
Renders formatted sections into markdown matching the existing
Daily-Note-Template, and writes them into the vault.

render_sections() is a pure function — testable without touching the
filesystem. write_daily_note() handles the actual file I/O.
"""

import datetime
from pathlib import Path

SECTION_HEADERS = {
    "technical_work": "🛠 Technical Work",
    "learning": "📚 Learning",
    "career": "💼 Career",
    "ideas": "💡 Ideas",
}

# Order of the four "Log" subsections, when present
LOG_ORDER = ["technical_work", "learning", "career", "ideas"]


def render_sections(sections: dict) -> str:
    """
    sections: {section_key: text} — only populated keys present.
    returns: markdown body, containing only the sections given.
    """
    parts = []

    if sections.get("today_focus"):
        parts.append(f"> [!focus] Today's Focus\n> {sections['today_focus']}")

    log_blocks = [
        f"### {SECTION_HEADERS[key]}\n{sections[key]}"
        for key in LOG_ORDER
        if sections.get(key)
    ]
    if log_blocks:
        parts.append("## 📝 Log\n\n" + "\n\n".join(log_blocks))

    if sections.get("end_of_day"):
        parts.append(f"## 🌙 End of Day\n{sections['end_of_day']}")

    return "\n\n".join(parts)


def _frontmatter(date: datetime.date) -> str:
    return (
        "---\n"
        f"date: {date.isoformat()}\n"
        "type: daily-note\n"
        "tags: [daily]\n"
        "---"
    )


def write_daily_note(vault_path: str, date: datetime.date, sections: dict) -> Path:
    """
    Creates today's daily note if it doesn't exist, or appends populated
    sections under a dated divider if it does. Existing content is never
    overwritten.
    """
    note_path = Path(vault_path) / "01-Daily-Notes" / f"{date.isoformat()}.md"
    note_path.parent.mkdir(parents=True, exist_ok=True)

    body = render_sections(sections)

    if not note_path.exists():
        content = f"{_frontmatter(date)}\n\n{body}\n"
        note_path.write_text(content, encoding="utf-8")
    else:
        existing = note_path.read_text(encoding="utf-8")
        timestamp = datetime.datetime.now().strftime("%H:%M")
        divider = f"\n\n---\n## 🌆 Daily Log Agent Entry — {timestamp}\n\n"
        note_path.write_text(existing + divider + body + "\n", encoding="utf-8")

    return note_path
