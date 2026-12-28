"""Choose available providers from persistent state."""

from datetime import datetime, timezone

from .quota import is_available


def parse_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def select_provider(candidates: list[str], state: dict, now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    providers = state.get("providers", {})
    for name in candidates:
        provider = providers.get(name, {})
        cooldown = provider.get("cooldown_until")
        if isinstance(cooldown, str):
            provider = dict(provider)
            provider["cooldown_until"] = parse_datetime(cooldown)
        if is_available(provider, now):
            limit = provider.get("limit")
            used = int(provider.get("used", 0))
            if limit is None or used < int(limit):
                return {"provider": name, "status": "available"}
    return {"provider": "manual_queue", "status": "manual_queue"}
