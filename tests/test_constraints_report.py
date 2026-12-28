from hir_youtube_ai_manager.constraints_report import constraints_report, parse_constraints


def test_parse_constraints(tmp_path):
    path = tmp_path / "constraints.txt"
    path.write_text("pytest==9.2.0\nrequests==2.34.2\n", encoding="utf-8")
    records = parse_constraints(str(path))
    assert len(records) == 2
    assert constraints_report(str(path))["status"] == "valid"


def test_unsupported_constraint(tmp_path):
    path = tmp_path / "constraints.txt"
    path.write_text("pytest>=8\n", encoding="utf-8")
    report = constraints_report(str(path))
    assert report["status"] == "review_required"
