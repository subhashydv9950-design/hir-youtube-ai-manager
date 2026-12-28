from hir_youtube_ai_manager.execution import SkillExecutor
import json


def registry():
    return {
        "skills": [
            {"name": "script-brief", "capability": "text", "providers": ["primary", "fallback"]},
        ]
    }


def test_skill_uses_first_successful_provider():
    executor = SkillExecutor(registry(), {})
    result = executor.execute("script-brief", lambda provider: f"result:{provider}")
    assert result["status"] == "success"
    assert result["provider"] == "primary"


def test_skill_falls_back():
    executor = SkillExecutor(registry(), {})

    def operation(provider):
        if provider == "primary":
            raise RuntimeError("quota")
        return "draft"

    result = executor.execute("script-brief", operation)
    assert result["provider"] == "fallback"
    assert result["result"] == "draft"


def test_unknown_skill_is_queued():
    executor = SkillExecutor(registry(), {})
    result = executor.execute("unknown", lambda provider: provider)
    assert result["status"] == "invalid_skill"
    assert result["provider"] == "manual_queue"


def test_success_persists_usage(tmp_path):
    state_path = tmp_path / "state.json"
    state_path.write_text(json.dumps({"providers": {}}), encoding="utf-8")
    executor = SkillExecutor(registry(), {}, str(state_path))
    result = executor.execute("script-brief", lambda provider: "draft")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert result["status"] == "success"
    assert state["providers"][result["provider"]]["used"] == 1


def test_executor_respects_persisted_limit(tmp_path):
    state_path = tmp_path / "state.json"
    state_path.write_text(json.dumps({"providers": {
        "primary": {"enabled": True, "used": 10, "limit": 10},
        "fallback": {"enabled": True, "used": 0, "limit": 10},
    }}), encoding="utf-8")

    executor = SkillExecutor(registry(), {}, str(state_path))
    result = executor.execute("script-brief", lambda provider: provider)
    assert result["provider"] == "fallback"


def test_paid_provider_is_removed_in_free_only_mode(tmp_path):
    paid_registry = {
        "skills": [{"name": "text", "capability": "text", "providers": ["openai", "local-template"]}]
    }
    executor = SkillExecutor(paid_registry, {}, str(tmp_path / "state.json"))
    result = executor.execute("text", lambda provider: provider)
    assert result["provider"] == "local-template"


def test_unvalidated_gemini_is_removed():
    gemini_registry = {
        "skills": [{"name": "text", "capability": "text", "providers": ["gemini", "manual_queue"]}]
    }
    executor = SkillExecutor(gemini_registry, {})
    result = executor.execute("text", lambda provider: provider)
    assert result["provider"] == "manual_queue"
