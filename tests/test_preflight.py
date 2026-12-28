from hir_youtube_ai_manager.preflight import preflight


def test_preflight_blocks_without_approval(tmp_path):
    captions = tmp_path / "captions.vtt"
    captions.write_text("WEBVTT\n", encoding="utf-8")
    result = preflight({
        "assets": [{"path": "asset.mp4", "rights": "licensed"}],
        "captions": str(captions),
        "sources": [{"title": "Source", "url": "https://example.gov"}],
        "reviewer": "owner",
        "duration_seconds": 30,
    })
    assert result["ready_for_private_upload"] is False
    assert "Human approval is required." in result["issues"]


def test_preflight_requires_assets(tmp_path):
    captions = tmp_path / "captions.vtt"
    captions.write_text("WEBVTT\n", encoding="utf-8")
    result = preflight({
        "assets": [],
        "captions": str(captions),
        "sources": [{"title": "Source"}],
        "reviewer": "owner",
        "duration_seconds": 30,
    })
    assert result["status"] == "blocked"

