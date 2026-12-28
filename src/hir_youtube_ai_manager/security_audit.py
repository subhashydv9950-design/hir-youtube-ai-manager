"""Static dependency/action audit helpers."""

import re
from pathlib import Path


ACTION_PATTERN = re.compile(r"^\s*-?\s*uses:\s*([^#\s]+)@", re.MULTILINE)


def audit_workflow_actions(root: str) -> list[dict]:
    findings = []
    workflow_dir = Path(root) / ".github" / "workflows"
    if not workflow_dir.is_dir():
        return findings
    for path in workflow_dir.glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        for action in ACTION_PATTERN.findall(text):
            if "/" in action and not action.startswith("./"):
                findings.append({
                    "path": str(path.relative_to(root)).replace("\\", "/"),
                    "action": action,
                    "status": "review_tag_or_sha",
                })
    for path in workflow_dir.glob("*.yaml"):
        text = path.read_text(encoding="utf-8")
        for action in ACTION_PATTERN.findall(text):
            if "/" in action and not action.startswith("./"):
                findings.append({
                    "path": str(path.relative_to(root)).replace("\\", "/"),
                    "action": action,
                    "status": "review_tag_or_sha",
                })
    return findings


def audit_python_manifest(path: str) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    declarations = re.findall(r'^\s*["\']?([A-Za-z0-9_.-]+(?:\[.*?\])?[><=!~].*?)["\']?[,]?\s*$', text, re.MULTILINE)
    return {
        "path": path,
        "project_declares_dependencies": "optional-dependencies" in text or "dependencies =" in text,
        "manifest_review": "pin and periodically audit",
    }


def audit_action_pinning(root: str) -> list[dict]:
    findings = []
    workflow_dir = Path(root) / ".github" / "workflows"
    for path in workflow_dir.glob("*.*ml"):
        if path.suffix not in {".yml", ".yaml"}:
            continue
        text = path.read_text(encoding="utf-8")
        for action in re.findall(r"^\s*-?\s*uses:\s*([^#\s]+)\s*$", text, re.MULTILINE):
            if action.startswith("./") or action.startswith("docker://"):
                continue
            if "@" not in action:
                findings.append({"path": str(path.relative_to(root)), "action": action, "status": "missing-ref"})
                continue
            name, ref = action.rsplit("@", 1)
            if not re.fullmatch(r"[0-9a-fA-F]{40}", ref):
                findings.append({"path": str(path.relative_to(root)), "action": name, "ref": ref, "status": "not-full-sha"})
    return findings
