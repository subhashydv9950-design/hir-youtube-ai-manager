import pytest

from hir_youtube_ai_manager.captions import build_vtt, format_timestamp


def test_build_vtt():
    vtt = build_vtt([
        {"start": 0, "end": 5, "text": "Hello"},
        {"start": 5, "end": 8.5, "text": "World"},
    ])
    assert vtt.startswith("WEBVTT")
    assert "00:00:00.000 --> 00:00:05.000" in vtt


def test_invalid_cue():
    with pytest.raises(ValueError):
        build_vtt([{"start": 5, "end": 4, "text": "Bad"}])


def test_timestamp():
    assert format_timestamp(3661) == "01:01:01.000"
