import json
from pathlib import Path

from hir_youtube_ai_manager.channel_profile import validate_channel_profile


PROFILE = Path(__file__).parents[1] / "config" / "channel_profile.example.json"


def test_example_profile_valid():
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    result = validate_channel_profile(profile)
    assert result["status"] == "valid"
    assert result["issues"] == []


def test_profile_requires_private_default():
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    profile["privacy_default"] = "public"
    result = validate_channel_profile(profile)
    assert result["status"] == "blocked"
    assert any("private" in issue for issue in result["issues"])

