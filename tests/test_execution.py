from hir_youtube_ai_manager.execution import SkillExecutor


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
