"""
Sends the filtered, non-skipped answers to Gemini in a single call and
gets back formatted section text as JSON.

The actual API call is isolated in `_call_gemini_raw()`. If your Tech Pulse
agent already has a working Gemini call (client setup, model name, retry/
quota handling), swap the body of that one function to match it exactly —
nothing else in this file needs to change.
"""

import json
import os

SYSTEM_INSTRUCTIONS = """You are formatting a personal daily engineering log.

Rules:
- Be factual and concise. No filler, no motivational language, no praise.
- Do not infer or add any detail beyond what is given in the input.
- Plain, direct sentences. Use bullet points only where they aid clarity.
- Only produce output for keys that are present in the input. Never invent
  or add an empty section for a key that wasn't given.
- If both "what_didnt_get_done" and "wrap_up" are present in the input,
  merge them into a single "end_of_day" output key — one tight paragraph,
  no padding. If only one of the two is present, "end_of_day" is just that
  one, written factually.
- Return ONLY valid JSON. No markdown code fences, no preamble, no comments.
  Output keys must be a subset of:
  today_focus, technical_work, learning, career, ideas, end_of_day
"""

# Placeholder default — verify this matches what you used in Tech Pulse.
MODEL_NAME = "gemini-2.5-flash"


def _call_gemini_raw(prompt: str) -> str:
    """
    Isolated API call. Default implementation below uses the
    google-generativeai SDK. Replace this function body if your Tech
    Pulse setup uses a different client pattern.
    """
    import google.generativeai as genai

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set in environment.")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt)
    return response.text


def _strip_fences(text: str) -> str:
    """Defensive cleanup in case the model wraps JSON in ```json fences anyway."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text
        if text.endswith("```"):
            text = text[: -3]
        if text.lower().startswith("json"):
            text = text[4:]
    return text.strip()


def format_log(filtered_answers: dict) -> dict:
    """
    filtered_answers: {question_key: answer_text} — already filtered,
    no skipped entries.

    returns: {section_key: formatted_text} — only for sections that
    have content. section_key is one of:
    today_focus, technical_work, learning, career, ideas, end_of_day
    """
    if not filtered_answers:
        return {}

    prompt = (
        SYSTEM_INSTRUCTIONS
        + "\n\nInput:\n"
        + json.dumps(filtered_answers, indent=2)
    )

    raw_response = _call_gemini_raw(prompt)
    cleaned = _strip_fences(raw_response)

    try:
        sections = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Gemini did not return valid JSON. Raw response:\n{raw_response}"
        ) from e

    allowed_keys = {
        "today_focus", "technical_work", "learning",
        "career", "ideas", "end_of_day",
    }
    return {k: v for k, v in sections.items() if k in allowed_keys and v}
