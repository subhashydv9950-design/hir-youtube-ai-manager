"""Channel operating profile validation."""


def validate_channel_profile(profile: dict) -> dict:
    required = {
        "channel_name", "niche", "audience", "languages", "cadence",
        "approval_owner", "allowed_topics", "prohibited_topics",
        "privacy_default", "comments_default",
    }
    missing = required - profile.keys()
    if missing:
        raise ValueError(f"missing profile fields: {', '.join(sorted(missing))}")

    issues = []
    for field in ("channel_name", "niche", "audience", "approval_owner"):
        if not str(profile[field]).strip():
            issues.append(f"{field} must not be empty")
    for field in ("languages", "allowed_topics", "prohibited_topics"):
        if not isinstance(profile[field], list) or not profile[field]:
            issues.append(f"{field} must be a non-empty list")
    if profile["privacy_default"] != "private":
        issues.append("privacy_default must be private")
    if profile["comments_default"] != "draft_only":
        issues.append("comments_default must be draft_only")

    return {
        "status": "valid" if not issues else "blocked",
        "issues": issues,
    }

