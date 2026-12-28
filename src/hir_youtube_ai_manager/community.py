"""Comment triage and draft reply generation. It never posts replies."""

import re

SPAM_TERMS = ("subscribe4subscribe", "check my channel", "buy followers", "whatsapp")
BLOCKED_TERMS = ("kill yourself", "i hate", "stupid")


def triage_comment(comment: dict) -> dict:
    text = str(comment.get("text", "")).strip()
    lowered = text.lower()
    if not text:
        raise ValueError("comment text must not be empty")

    if any(term in lowered for term in BLOCKED_TERMS):
        disposition = "hide_or_escalate"
    elif any(term in lowered for term in SPAM_TERMS) or re.search(r"(https?://|www\\.)", lowered):
        disposition = "spam_review"
    elif "?" in text:
        disposition = "answer_draft"
    else:
        disposition = "positive_or_neutral"

    reply = ""
    if disposition == "answer_draft":
        reply = "Thanks for the question. Please share the exact timestamp/topic so we can address it accurately."
    elif disposition == "positive_or_neutral":
        reply = "Thanks for watching and sharing your perspective."

    return {
        "id": comment.get("id"),
        "disposition": disposition,
        "reply_draft": reply,
        "posting_authorized": False,
    }

