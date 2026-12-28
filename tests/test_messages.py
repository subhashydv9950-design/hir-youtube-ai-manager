import pytest

from hir_youtube_ai_manager.messages import agent_message, validate_message


def test_agent_message_round_trip():
    message = agent_message("research", "content", "run-001", "sources.ready", {"source_count": 3})
    assert validate_message(message)["status"] == "valid"
    assert message["correlation_id"] == "run-001"


def test_agent_message_requires_fields():
    with pytest.raises(ValueError):
        agent_message("", "content", "run-001", "sources.ready", {})


def test_payload_must_be_object():
    with pytest.raises(ValueError):
        agent_message("research", "content", "run-001", "sources.ready", [])
