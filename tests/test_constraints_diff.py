from hir_youtube_ai_manager.constraints_diff import constraints_diff


def test_constraints_diff(tmp_path):
    old = tmp_path / "old.txt"
    new = tmp_path / "new.txt"
    old.write_text("pytest==9.2.0\nrequests==2.31.0\n", encoding="utf-8")
    new.write_text("pytest==9.2.0\nrequests==2.34.2\nurllib3==2.8.1\n", encoding="utf-8")
    diff = constraints_diff(str(old), str(new))
    assert diff["status"] == "review_required"
    assert diff["added"] == ["urllib3"]
    assert diff["changed"][0]["name"] == "requests"


def test_unchanged(tmp_path):
    old = tmp_path / "old.txt"
    new = tmp_path / "new.txt"
    old.write_text("pytest==9.2.0\n", encoding="utf-8")
    new.write_text("pytest==9.2.0\n", encoding="utf-8")
    assert constraints_diff(str(old), str(new))["status"] == "unchanged"
