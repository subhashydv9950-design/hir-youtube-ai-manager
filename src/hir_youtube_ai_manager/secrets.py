"""Secret presence validation without handling secret values."""


def validate_secret_presence(presence: dict[str, bool]) -> dict:
    if not isinstance(presence, dict):
        raise ValueError("secret presence map is required")
    missing = [name for name, present in presence.items() if not present]
    configured = [name for name, present in presence.items() if present]
    return {
        "status": "ready" if not missing else "blocked",
        "configured": configured,
        "missing": missing,
    }
