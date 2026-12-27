import pytest

from hir_youtube_ai_manager.pipeline import build_draft


def test_build_draft():
    draft = build_draft("How solar panels work")
    assert draft["topic"] == "How solar panels work"
    assert draft["status"] == "draft_requires_human_review"
    assert draft["policy"]["upload"] == "blocked_until_human_approval"


def test_empty_topic():
    with pytest.raises(ValueError):
        build_draft(" ")

