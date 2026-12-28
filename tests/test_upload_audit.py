from hir_youtube_ai_manager.upload_audit import audit_upload


def test_private_upload_audit():
    result = audit_upload({"id": "abc", "privacy": "private"}, human_confirmed_private=True)
    assert result["status"] == "audited_private"
    assert result["action"] == "none"


def test_public_upload_is_blocked():
    result = audit_upload({"id": "abc", "privacy": "public"}, human_confirmed_private=True)
    assert result["status"] == "blocked_review"
    assert "not private" in " ".join(result["issues"])


def test_missing_video_id():
    result = audit_upload({"id": "", "privacy": "private"}, human_confirmed_private=True)
    assert result["status"] == "blocked_review"
    assert "Video ID is required." in result["issues"]
