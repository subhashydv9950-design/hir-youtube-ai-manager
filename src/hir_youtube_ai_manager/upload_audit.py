"""Post-upload audit contract for private-only YouTube uploads."""

from datetime import datetime, timezone


def audit_upload(video: dict, *, human_confirmed_private: bool = False) -> dict:
    required = {"id", "privacy"}
    missing = required - video.keys()
    if missing:
        raise ValueError(f"missing upload fields: {', '.join(sorted(missing))}")

    privacy = str(video["privacy"]).lower()
    issues = []
    if privacy != "private":
        issues.append("Uploaded video is not private.")
    if not human_confirmed_private:
        issues.append("Private visibility is not human-confirmed.")
    if not str(video["id"]).strip():
        issues.append("Video ID is required.")

    return {
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "video_id": video["id"],
        "privacy": privacy,
        "status": "audited_private" if not issues else "blocked_review",
        "issues": issues,
        "action": "none" if not issues else "quarantine_and_revoke_public_links",
    }

