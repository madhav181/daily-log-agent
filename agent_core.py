"""
Core logic for the daily log agent: question list, and the skip-on-'--' filter.

Kept free of API calls and filesystem I/O so it can be tested in isolation
and reused by any future interface (web, Telegram) without change.
"""

# Order matters — this is the order questions are asked in.
QUESTIONS = [
    {"key": "today_focus", "prompt": "One-line focus for today?"},
    {"key": "technical_work", "prompt": "Technical work — what did you do?"},
    {"key": "learning", "prompt": "Learning — anything studied or read today?"},
    {"key": "career", "prompt": "Career / job search — any activity today?"},
    {"key": "what_didnt_get_done", "prompt": "What didn't get done today, and why?"},
    {"key": "ideas", "prompt": "Anything else — ideas, insights, things worth remembering?"},
    {"key": "wrap_up", "prompt": "End of day — quick wrap-up. What carries into tomorrow?"},
]

SKIP_TOKEN = "--"


def is_skipped(answer: str) -> bool:
    """An answer counts as skipped if it's '--' or blank."""
    stripped = answer.strip()
    return stripped == SKIP_TOKEN or stripped == ""


def filter_answers(raw_answers: dict) -> dict:
    """
    Drop any skipped answer entirely. The model never sees a skipped
    category, so it can't reintroduce it later.

    raw_answers: {question_key: answer_text}
    returns: same shape, minus any skipped entries
    """
    return {
        key: value.strip()
        for key, value in raw_answers.items()
        if not is_skipped(value)
    }
