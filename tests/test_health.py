from hir_youtube_ai_manager.health import supervisor_decision


def test_first_failure_is_retried_once():
    decision = supervisor_decision([
        {"databaseId": 123, "conclusion": "failure", "attempt": 1},
    ])
    assert decision["rerun_ids"] == [123]
    assert decision["status"] == "attention_required"


def test_second_attempt_is_not_retried():
    decision = supervisor_decision([
        {"databaseId": 123, "conclusion": "failure", "attempt": 2},
    ])
    assert decision["rerun_ids"] == []


def test_success_is_healthy():
    decision = supervisor_decision([
        {"databaseId": 123, "conclusion": "success", "attempt": 1},
    ])
    assert decision["status"] == "healthy"

