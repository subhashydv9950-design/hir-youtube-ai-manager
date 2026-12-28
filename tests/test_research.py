import pytest

from hir_youtube_ai_manager.research import validate_source, verify_research


def test_primary_source_hint():
    source = validate_source({
        "title": "How solar works",
        "url": "https://www.energy.gov/eere/solar/how-solar-works",
        "publisher": "U.S. Department of Energy",
        "published": "2024-01-01",
        "claim_supported": True,
    })
    assert source["source_type"] == "primary_or_authoritative_hint"
    assert source["verification"] == "pending_human_review"


def test_research_blocks_without_source():
    result = verify_research([])
    assert result["status"] == "blocked_needs_sources"


def test_research_requires_absolute_url():
    with pytest.raises(ValueError):
        validate_source({
            "title": "Test",
            "url": "not-a-url",
            "publisher": "Test",
            "published": "2024-01-01",
            "claim_supported": True,
        })
