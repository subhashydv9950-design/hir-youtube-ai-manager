import json

import pytest

from datetime import datetime, timedelta, timezone

from hir_youtube_ai_manager.state_store import (
    load_state,
    reconcile_provider_state,
    save_state,
    touch_state,
)


def test_round_trip(tmp_path):
    path = tmp_path / "state.json"
    save_state(str(path), {"providers": {"a": {"used": 2}}})
    assert load_state(str(path))["providers"]["a"]["used"] == 2


def test_missing_file(tmp_path):
    assert load_state(str(tmp_path / "missing.json")) == {}


def test_invalid_json(tmp_path):
    path = tmp_path / "state.json"
    path.write_text("{bad", encoding="utf-8")
    with pytest.raises(ValueError):
        load_state(str(path))


def test_save_rejects_non_object(tmp_path):
    with pytest.raises(ValueError):
        save_state(str(tmp_path / "state.json"), [])


def test_touch_state(tmp_path):
    path = tmp_path / "state.json"
    save_state(str(path), {"providers": {}})
    state = touch_state(str(path), "primary")
    assert state["updated_at"]
    assert "last_seen" in state["providers"]["primary"]


def test_reconcile_expired_cooldown_and_reset():
    now = datetime(2026, 1, 2, tzinfo=timezone.utc)
    state = {
        "providers": {
            "cooldown": {
                "enabled": False,
                "cooldown_until": (now - timedelta(hours=1)).isoformat(),
            },
            "quota": {
                "enabled": False,
                "used": 10,
                "limit": 10,
                "reset_at": (now - timedelta(hours=1)).isoformat(),
            },
        }
    }
    updated = reconcile_provider_state(state, now)
    assert updated["providers"]["cooldown"]["enabled"] is True
    assert "cooldown_until" not in updated["providers"]["cooldown"]
    assert updated["providers"]["quota"]["enabled"] is True
    assert updated["providers"]["quota"]["used"] == 0
