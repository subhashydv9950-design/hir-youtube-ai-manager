import pytest

from hir_youtube_ai_manager.orchestrator import create_run


def test_create_run_manifest():
    run = create_run("How solar panels work", "run-001")
    assert run["run_id"] == "run-001"
    assert [phase["name"] for phase in run["phases"]] == [
        "research", "content", "rights_preflight", "approval",
        "private_upload", "post_upload_audit",
    ]
    assert run["publishing"]["public_upload"] == "blocked"
    assert run["publishing"]["comments"] == "blocked"


@pytest.mark.parametrize(("topic", "run_id"), [("", "run"), ("topic", "")])
def test_create_run_requires_values(topic, run_id):
    with pytest.raises(ValueError):
        create_run(topic, run_id)
