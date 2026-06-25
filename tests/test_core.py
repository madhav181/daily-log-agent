import datetime

from agent_core import filter_answers, is_skipped
from obsidian_writer import render_sections, write_daily_note


def test_is_skipped():
    assert is_skipped("--")
    assert is_skipped("")
    assert is_skipped("   ")
    assert not is_skipped("Worked on PEX extraction")


def test_filter_answers_drops_skipped():
    raw = {
        "today_focus": "Finish thesis chapter 4",
        "technical_work": "--",
        "learning": "Read Razavi ch. 12",
        "career": "",
        "ideas": "Maybe automate company research too",
        "what_didnt_get_done": "--",
        "wrap_up": "Tired, sleep early",
    }
    result = filter_answers(raw)

    assert "technical_work" not in result
    assert "career" not in result
    assert "what_didnt_get_done" not in result
    assert result["today_focus"] == "Finish thesis chapter 4"
    assert result["learning"] == "Read Razavi ch. 12"
    assert result["wrap_up"] == "Tired, sleep early"


def test_render_sections_only_includes_populated():
    sections = {
        "today_focus": "Finish chapter 4",
        "learning": "Read Razavi ch. 12",
    }
    md = render_sections(sections)

    assert "Today's Focus" in md
    assert "📚 Learning" in md
    assert "🛠 Technical Work" not in md  # not given, must not appear
    assert "💼 Career" not in md
    assert "🌙 End of Day" not in md


def test_render_sections_skips_log_header_if_no_log_items():
    sections = {"today_focus": "Just the focus, nothing else"}
    md = render_sections(sections)

    assert "📝 Log" not in md  # no log subsections present -> no Log header


def test_write_daily_note_creates_new_file(tmp_path):
    vault = tmp_path / "vault"
    date = datetime.date(2026, 6, 25)
    sections = {"technical_work": "Fixed parasitic extraction bug"}

    note_path = write_daily_note(str(vault), date, sections)

    assert note_path.exists()
    content = note_path.read_text()
    assert "date: 2026-06-25" in content
    assert "Fixed parasitic extraction bug" in content


def test_write_daily_note_appends_to_existing_without_overwriting(tmp_path):
    vault = tmp_path / "vault"
    notes_dir = vault / "01-Daily-Notes"
    notes_dir.mkdir(parents=True)
    date = datetime.date(2026, 6, 25)
    note_file = notes_dir / "2026-06-25.md"
    note_file.write_text("---\ndate: 2026-06-25\n---\n\nHand-written morning note.\n")

    sections = {"ideas": "New idea: automate the habit tracker too"}
    note_path = write_daily_note(str(vault), date, sections)

    content = note_path.read_text()
    assert "Hand-written morning note." in content  # original preserved
    assert "Daily Log Agent Entry" in content
    assert "automate the habit tracker too" in content
