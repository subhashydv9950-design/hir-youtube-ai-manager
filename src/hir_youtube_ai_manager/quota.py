"""Local provider quota/cooldown state."""

from datetime import datetime, timezone


def is_available(provider: dict, now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    cooldown_until = provider.get("cooldown_until")
    if cooldown_until:
        if cooldown_until.tzinfo is None:
            cooldown_until = cooldown_until.replace(tzinfo=timezone.utc)
        if now < cooldown_until:
            return False
        return True
    return provider.get("enabled", True)


def record_usage(provider: dict, units: int = 1) -> dict:
    if units < 0:
        raise ValueError("units must not be negative")
    updated = dict(provider)
    updated["used"] = int(provider.get("used", 0)) + units
    limit = provider.get("limit")
    if limit is not None and updated["used"] >= int(limit):
        updated["enabled"] = False
    return updated


def apply_quota_cooldown(provider: dict, cooldown_until: datetime) -> dict:
    updated = dict(provider)
    updated["cooldown_until"] = cooldown_until
    updated["enabled"] = False
    return updated

