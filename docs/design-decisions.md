# Design Decisions

## Skip filtering happens in code, not in the prompt

A skipped answer (`--` or blank) is removed from the data before it's
sent to Gemini. The model is never told "skip this category" — it simply
never sees the category at all. This makes the skip behavior deterministic
and independent of model compliance.

## End of Day is a merge of two questions

"What didn't get done" and "wrap-up" both map to a single `end_of_day`
output section. Gemini is instructed to merge both into one paragraph if
both are present, or use whichever one is present if only one is. If both
are skipped, `end_of_day` never appears.

## JSON output contract, not raw markdown

Gemini returns `{section_key: text}` JSON rather than markdown directly.
This makes parsing deterministic — no regex against AI-generated markdown,
no risk of the model inventing extra headers. `obsidian_writer.py` owns
all markdown structure; the model only owns sentence-level content.

## Existing-note handling: append, never merge

If today's note already exists (e.g. opened earlier for an unrelated
note), v0.1 appends new sections under a dated divider rather than trying
to merge into existing headers. Risk of corrupting hand-written content
is too high for a first version. Smart merging is a candidate for a later
version once the basics are proven stable.

## Sections intentionally left out of v0.1

- `🔗 Notes Created or Updated` — requires tracking other Obsidian notes
  created the same day, which this version has no visibility into.
- Navigation links (prev/next day) — trivial to add but out of scope
  until the core pipeline is proven.

## Gemini call is isolated behind one function

`formatter._call_gemini_raw()` is the only place that touches the actual
SDK call. If the Tech Pulse agent's existing client setup, model name, or
quota/retry handling differs from the default here, swap the body of that
one function — no other file needs to change.

---

## Version roadmap

| Version | Adds | Interface | Output |
|---|---|---|---|
| v0.1 | Fixed questions, skip filtering, single formatting call | Terminal | Obsidian only |
| v0.2 | Notion API integration, new Daily Log database | Terminal | Obsidian + Notion |
| v0.3 | Hybrid follow-up (Gemini asks ONE extra question per answer if needed) | Terminal | Obsidian + Notion |
| v0.4 | File-context ingestion — informs follow-ups, embeds relevant parts in the note | Terminal | Obsidian + Notion |
| v0.5 | Local Flask web page | Web | Obsidian + Notion |
| v0.6 | Telegram bot as second front door | Web + Telegram | Obsidian + Notion |

Rationale for this order: Notion only affects the output side and can be
added with zero risk to the conversation logic. The web/Telegram
interfaces are deferred until the conversation shape (fixed -> hybrid ->
file-aware) is fully settled, since a stateful UI would otherwise need
reworking at each step a terminal's input/print loop absorbs for free.
