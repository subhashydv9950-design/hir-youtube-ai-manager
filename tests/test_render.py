import pytest

from hir_youtube_ai_manager.render import render_command


def test_video_render_command(tmp_path):
    video = tmp_path / "licensed.mp4"
    captions = tmp_path / "captions.vtt"
    video.write_bytes(b"video")
    captions.write_text("WEBVTT\n", encoding="utf-8")
    command = render_command(str(video), str(captions), str(tmp_path / "draft.mp4"))
    assert command[0] == "ffmpeg"
    assert "libx264" in command
    assert str(tmp_path / "draft.mp4") == command[-1]


def test_missing_asset(tmp_path):
    captions = tmp_path / "captions.vtt"
    captions.write_text("WEBVTT\n", encoding="utf-8")
    with pytest.raises(FileNotFoundError):
        render_command(str(tmp_path / "missing.mp4"), str(captions), str(tmp_path / "draft.mp4"))


def test_image_asset(tmp_path):
    image = tmp_path / "licensed.png"
    captions = tmp_path / "captions.vtt"
    image.write_bytes(b"png")
    captions.write_text("WEBVTT\n", encoding="utf-8")
    command = render_command(str(image), str(captions), str(tmp_path / "draft.mp4"))
    assert "-loop" in command
