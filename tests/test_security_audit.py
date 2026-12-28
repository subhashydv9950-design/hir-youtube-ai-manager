from hir_youtube_ai_manager.security_audit import (
    audit_action_pinning,
    audit_python_manifest,
    audit_workflow_actions,
)


def test_workflow_action_audit(tmp_path):
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text("steps:\n  - uses: actions/checkout@v4\n", encoding="utf-8")
    findings = audit_workflow_actions(str(tmp_path))
    assert findings
    assert findings[0]["action"] == "actions/checkout"


def test_manifest_audit(tmp_path):
    manifest = tmp_path / "pyproject.toml"
    manifest.write_text('[project.optional-dependencies]\ndev=["pytest>=8"]\n', encoding="utf-8")
    result = audit_python_manifest(str(manifest))
    assert result["project_declares_dependencies"] is True


def test_tag_action_needs_sha_review(tmp_path):
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text("steps:\n  - uses: actions/checkout@v4\n", encoding="utf-8")
    findings = audit_action_pinning(str(tmp_path))
    assert findings
    assert findings[0]["status"] == "not-full-sha"


def test_full_sha_is_clean(tmp_path):
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    sha = "a" * 40
    (workflows / "test.yml").write_text(f"steps:\n  - uses: actions/checkout@{sha}\n", encoding="utf-8")
    assert audit_action_pinning(str(tmp_path)) == []
