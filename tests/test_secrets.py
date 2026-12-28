from hir_youtube_ai_manager.secrets import validate_secret_presence


def test_secret_presence():
    result = validate_secret_presence({
        "OPENAI_API_KEY": False,
        "GEMINI_API_KEY": True,
    })
    assert result["status"] == "blocked"
    assert result["configured"] == ["GEMINI_API_KEY"]
    assert result["missing"] == ["OPENAI_API_KEY"]
