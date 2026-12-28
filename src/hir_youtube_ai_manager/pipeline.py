from datetime import datetime, timezone

from .content import build_content_brief
from .research import verify_research


def build_draft(topic: str) -> dict:
    topic = topic.strip()
    if not topic:
        raise ValueError("topic must not be empty")

    return {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "topic": topic,
        "status": "draft_requires_human_review",
        "research": verify_research([]),
        **build_content_brief(topic),
        "policy": {
            "upload": "blocked_until_human_approval",
            "comments": "blocked_until_human_approval",
            "copyright": "requires_source_and_rights_review",
        },
    }

