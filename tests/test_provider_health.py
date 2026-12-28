import pytest

from hir_youtube_ai_manager.provider_health import (
    apply_probe_snapshot,
    credential_probe,
    classify_error,
    external_probe_request,
    health_decision,
    probe_local_provider,
)


@pytest.mark.parametrize(
    ("error", "kind"),
    [
        ("HTTP 429: quota exceeded", "quota"),
        ("401 Unauthorized", "auth"),
        ("gateway timeout 504", "transient"),
        ("invalid response", "provider_error"),
    ],
)
def test_classify_error(error, kind):
    assert classify_error(error) == kind


def test_health_decisions():
    assert health_decision("primary")["status"] == "healthy"
    assert health_decision("primary", "429 quota")["action"] == "cooldown"
    assert health_decision("primary", "401 unauthorized")["action"] == "manual_queue"


def test_local_probe():
    result = probe_local_provider("local-template")
    assert result["status"] == "healthy"


def test_probe_snapshot_persists():
    state = {"providers": {}}
    probe = probe_local_provider("local-template")
    updated = apply_probe_snapshot(state, probe)
    assert updated["providers"]["local-template"]["health_status"] == "healthy"


def test_credential_probe_does_not_require_values():
    result = credential_probe({"OPENAI_API_KEY": False, "GEMINI_API_KEY": False})
    assert result["status"] == "blocked"
    assert result["live_probe"] == "blocked"
    assert set(result["missing"]) == {"OPENAI_API_KEY", "GEMINI_API_KEY"}


def test_external_probe_missing_credential():
    result = external_probe_request("openai", None)
    assert result["status"] == "blocked"
    assert "credential_missing" in result["reason"]


def test_external_probe_unsupported():
    with pytest.raises(ValueError):
        external_probe_request("unknown", "key")


def test_gemini_missing_credential():
    result = external_probe_request("gemini", None)
    assert result["status"] == "blocked"
