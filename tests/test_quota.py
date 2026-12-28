from datetime import datetime, timedelta, timezone

import pytest

from hir_youtube_ai_manager.quota import apply_quota_cooldown, is_available, record_usage


def test_usage_limit_disables_provider():
    provider = {"name": "free-model", "enabled": True, "used": 9, "limit": 10}
    updated = record_usage(provider)
    assert updated["enabled"] is False
    assert updated["used"] == 10


def test_negative_usage_rejected():
    with pytest.raises(ValueError):
        record_usage({"enabled": True}, -1)


def test_cooldown_expires():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    provider = apply_quota_cooldown({"enabled": True}, now + timedelta(hours=1))
    assert is_available(provider, now) is False
    assert is_available(provider, now + timedelta(hours=2)) is True
