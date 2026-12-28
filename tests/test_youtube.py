import pytest

from hir_youtube_ai_manager.youtube import upload_private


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
