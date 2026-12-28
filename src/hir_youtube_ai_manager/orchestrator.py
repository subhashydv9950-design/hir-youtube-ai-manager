"""Unified in-memory run manifest for policy-gated channel operations."""

from datetime import datetime, timezone

from .pipeline import build_draft


def create_run(topic: str, run_id: str) -> dict:
    topic = topic.strip()
    run_id = run_id.strip()
    if not topic or not run_id:
        raise ValueError("topic and run_id are required")

    draft = build_draft(topic)
    return {
        "run_id": run_id,
        "topic": topic,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "phases": [
            {"name": "research", "status": draft["research"]["status"]},
            {"name": "content", "status": "draft_generated"},
            {"name": "rights_preflight", "status": "not_started"},
            {"name": "approval", "status": "blocked"},
            {"name": "private_upload", "status": "blocked"},
            {"name": "post_upload_audit", "status": "not_started"},
        ],
        "draft": draft,
        "publishing": {
            "youtube_upload": "blocked",
            "public_upload": "blocked",
            "comments": "blocked",
        },
    }

