import pytest

from hir_youtube_ai_manager.youtube import check_oauth_setup, check_private_smoke, upload_private


def test_private_upload_requires_approval(tmp_path, monkeypatch):
    video = tmp_path / "draft.mp4"
    video.write_bytes(b"video")
    monkeypatch.delenv("HIR_APPROVED_PRIVATE_UPLOAD", raising=False)
    with pytest.raises(PermissionError):
        upload_private(str(video), "Title", "Description")


def test_private_upload_requires_existing_file(monkeypatch):
    monkeypatch.setenv("HIR_APPROVED_PRIVATE_UPLOAD", "true")
    with pytest.raises(FileNotFoundError):
        upload_private("missing.mp4", "Title", "Description")


def test_oauth_check_does_not_expose_paths(monkeypatch):
    monkeypatch.delenv("YOUTUBE_CLIENT_SECRETS_FILE", raising=False)
    monkeypatch.delenv("YOUTUBE_TOKEN_FILE", raising=False)
    result = check_oauth_setup()
    assert result["privacy"] == "private"
    assert result["scope"] == "https://www.googleapis.com/auth/youtube.upload"
    assert "YOUTUBE_CLIENT_SECRETS_FILE" in " ".join(result["issues"])


def test_private_smoke_check_blocks_missing_video(monkeypatch):
    monkeypatch.delenv("YOUTUBE_CLIENT_SECRETS_FILE", raising=False)
    monkeypatch.delenv("YOUTUBE_TOKEN_FILE", raising=False)
    monkeypatch.delenv("HIR_APPROVED_PRIVATE_UPLOAD", raising=False)
    result = check_private_smoke("missing.mp4")
    assert result["ready"] is False
    assert result["live_call"] == "blocked"
    assert result["privacy"] == "private"
