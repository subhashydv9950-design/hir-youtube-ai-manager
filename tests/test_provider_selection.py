from datetime import datetime, timedelta, timezone

from hir_youtube_ai_manager.provider_selection import select_provider


def test_selects_first_available():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    state = {"providers": {"primary": {"enabled": True}, "fallback": {"enabled": True}}}
    assert select_provider(["primary", "fallback"], state, now)["provider"] == "primary"


def test_limit_falls_back():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    state = {"providers": {
        "primary": {"enabled": True, "used": 10, "limit": 10},
        "fallback": {"enabled": True, "used": 1, "limit": 10},
    }}
    assert select_provider(["primary", "fallback"], state, now)["provider"] == "fallback"


def test_cooldown_falls_back():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    state = {"providers": {
        "primary": {"enabled": False, "cooldown_until": (now + timedelta(hours=1)).isoformat()},
        "fallback": {"enabled": True},
    }}
    assert select_provider(["primary", "fallback"], state, now)["provider"] == "fallback"


def test_manual_queue_when_none_available():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    state = {"providers": {"primary": {"enabled": False}}}
    assert select_provider(["primary"], state, now)["status"] == "manual_queue"


def test_unhealthy_provider_is_skipped():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    state = {"providers": {
        "primary": {"enabled": True, "health_status": "unhealthy", "health_action": "cooldown"},
        "fallback": {"enabled": True, "health_status": "healthy", "health_action": "use"},
    }}
    assert select_provider(["primary", "fallback"], state, now)["provider"] == "fallback"
