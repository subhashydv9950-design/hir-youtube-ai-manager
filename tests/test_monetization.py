import pytest

from hir_youtube_ai_manager.monetization import monetization_readiness


def strong_profile():
    return {
        "country": "India",
        "subscriber_count": 1000,
        "public_watch_hours_365d": 4000,
        "valid_public_shorts_views_90d": 0,
        "original_value": "yes",
        "reused_content_risk": "low",
        "copyright_claims": 0,
        "community_guidelines_status": "good",
    }


def test_readiness_does_not_assert_eligibility():
    result = monetization_readiness(strong_profile())
    assert result["threshold_candidate"] is True
    assert result["issues"] == []
    assert "No monetization eligibility" in result["claim"]


def test_reused_content_and_claims_block():
    profile = strong_profile()
    profile["reused_content_risk"] = "high"
    profile["copyright_claims"] = 1
    result = monetization_readiness(profile)
    assert any("Reused-content" in issue for issue in result["issues"])
    assert any("copyright" in issue for issue in result["issues"])


def test_missing_field():
    with pytest.raises(ValueError):
        monetization_readiness({"country": "India"})

