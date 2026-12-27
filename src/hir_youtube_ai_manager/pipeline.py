from datetime import datetime, timezone


def build_draft(topic: str) -> dict:
    topic = topic.strip()
    if not topic:
        raise ValueError("topic must not be empty")

    return {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "topic": topic,
        "status": "draft_requires_human_review",
        "research": {
            "status": "pending",
            "brief": "Add verified primary/authoritative sources; do not publish unverified claims.",
        },
        "script": {
            "status": "pending",
            "outline": [
                "Hook and learning goal",
                "Core explanation",
                "Worked example or analogy",
                "Common misconceptions",
                "Summary and sources",
            ],
        },
        "metadata": {
            "title_candidates": [],
            "description": "",
            "hashtags": [],
            "chapters": [],
        },
        "thumbnail": {"status": "pending", "variants": []},
        "policy": {
            "upload": "blocked_until_human_approval",
            "comments": "blocked_until_human_approval",
            "copyright": "requires_source_and_rights_review",
        },
    }

