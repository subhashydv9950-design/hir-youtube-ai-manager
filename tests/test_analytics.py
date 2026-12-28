from hir_youtube_ai_manager.analytics import analyze_metrics


def test_low_ctr_recommendation():
    result = analyze_metrics({
        "views": 100,
        "watch_hours": 30,
        "subscribers_gained": 2,
        "impressions": 1000,
        "impressions_clicked": 30,
    })
    assert result["ctr"] == 0.03
    assert any("thumbnail" in item.lower() for item in result["recommendations"])


def test_missing_metric():
    try:
        analyze_metrics({"views": 1})
    except ValueError as exc:
        assert "missing metrics" in str(exc)
    else:
        raise AssertionError("expected ValueError")

