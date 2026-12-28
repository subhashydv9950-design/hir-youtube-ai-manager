import json

import pytest

from hir_youtube_ai_manager.state_store import load_state, save_state, touch_state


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
