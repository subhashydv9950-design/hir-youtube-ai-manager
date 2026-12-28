from hir_youtube_ai_manager.secret_scan import scan_text


def test_detects_github_token():
    findings = scan_text("token=ghp_" + ("A" * 20))
    assert "github_token" in findings


def test_private_key_marker():
    marker = "-----BEGIN " + "PRIVATE KEY-----"
    findings = scan_text(marker)
    assert "private_key" in findings


def test_clean_text():
    assert scan_text("ordinary documentation") == []
