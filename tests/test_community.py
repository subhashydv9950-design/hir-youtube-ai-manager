import pytest

from hir_youtube_ai_manager.community import triage_comment


def test_question_gets_draft_without_posting():
    result = triage_comment({"id": "1", "text": "How does this work?"})
    assert result["disposition"] == "answer_draft"
    assert result["posting_authorized"] is False
    assert result["reply_draft"]


def test_spam_link_review():
    result = triage_comment({"id": "2", "text": "Visit https://spam.example"})
    assert result["disposition"] == "spam_review"


def test_empty_comment():
    with pytest.raises(ValueError):
        triage_comment({"text": " "})

