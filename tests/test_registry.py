import json
from pathlib import Path

from hir_youtube_ai_manager.registry import validate_registry


def test_registry_valid():
    path = Path(__file__).parents[1] / "config" / "registry.json"
    registry = json.loads(path.read_text(encoding="utf-8"))
    result = validate_registry(registry)
    assert result["status"] == "valid"
    assert result["agent_count"] == 7
    assert result["skill_count"] == 13


def test_unknown_skill_blocked():
    result = validate_registry({
        "agents": [{"name": "x", "skills": ["missing"], "status": "enabled"}],
        "skills": [],
    })
    assert result["status"] == "blocked"
