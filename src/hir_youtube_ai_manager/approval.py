"""Approval-state contract for private YouTube uploads."""

APPROVED_LABEL = "youtube-private-approved"


def is_private_upload_approved(issue: dict) -> bool:
    labels = {str(label).lower() for label in issue.get("labels", [])}
    comments = [str(comment).lower() for comment in issue.get("comments", [])]
    labeled = APPROVED_LABEL in labels
    confirmed = any(
        "approved for private upload" in comment
        and "by channel owner" in comment
        for comment in comments
    )
    return labeled and confirmed


def upload_environment(issue: dict) -> dict:
    approved = is_private_upload_approved(issue)
    return {
        "approved": approved,
        "hir_approved_private_upload": "true" if approved else "false",
        "privacy": "private" if approved else "blocked",
    }
