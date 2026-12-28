import pytest

from hir_youtube_ai_manager.content import build_content_brief


def test_content_brief():
    brief = build_content_brief("How solar panels work")
    assert brief["script"]["status"] == "template_generated_requires_edit"
    assert len(brief["metadata"]["title_candidates"]) == 3
    assert len(brief["thumbnail"]["variants"]) == 3


def test_empty_content_topic():
    with pytest.raises(ValueError):
        build_content_brief(" ")
