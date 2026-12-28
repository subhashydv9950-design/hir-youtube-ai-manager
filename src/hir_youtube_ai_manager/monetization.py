"""Policy/readiness checks for monetization claims; not eligibility determination."""


def monetization_readiness(profile: dict) -> dict:
    required = {
        "country", "subscriber_count", "public_watch_hours_365d",
        "valid_public_shorts_views_90d", "original_value", "reused_content_risk",
        "copyright_claims", "community_guidelines_status",
    }
    missing = required - profile.keys()
    if missing:
        raise ValueError(f"missing monetization fields: {', '.join(sorted(missing))}")

    issues = []
    if str(profile["country"]).strip() == "":
        issues.append("Country/region is required.")
    if str(profile["original_value"]).lower() not in {"yes", "true", "confirmed"}:
        issues.append("Original educational value must be confirmed.")
    if str(profile["reused_content_risk"]).lower() in {"high", "unknown"}:
        issues.append("Reused-content risk requires human/manual review.")
    if int(profile["copyright_claims"]) > 0:
        issues.append("Resolve copyright claims before monetization review.")
    if str(profile["community_guidelines_status"]).lower() != "good":
        issues.append("Community Guidelines status must be good.")

    subscribers = int(profile["subscriber_count"])
    watch_hours = int(profile["public_watch_hours_365d"])
    shorts_views = int(profile["valid_public_shorts_views_90d"])
    threshold_candidate = (subscribers >= 1000 and watch_hours >= 4000) or (
        subscribers >= 1000 and shorts_views >= 10000000
    )
    if not threshold_candidate:
        issues.append("Documented YPP threshold indicators are not currently met; verify current YouTube requirements.")

    return {
        "status": "manual_review_required",
        "threshold_candidate": threshold_candidate,
        "issues": issues,
        "claim": "No monetization eligibility is asserted; verify in YouTube Studio/current official policy.",
    }

