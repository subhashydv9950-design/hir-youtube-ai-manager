"""Pre-publish/preflight policy checks."""

from pathlib import Path


def preflight(manifest: dict, *, human_approval: bool = False) -> dict:
    required = {"assets", "captions", "sources", "reviewer", "duration_seconds"}
    missing = required - manifest.keys()
    if missing:
        raise ValueError(f"missing manifest fields: {', '.join(sorted(missing))}")

    assets = manifest["assets"]
    issues = []
    if not isinstance(assets, list) or not assets:
        issues.append("A non-empty assets list is required.")
        invalid_assets = []
    else:
        invalid_assets = [item for item in assets if not item.get("path") or item.get("rights") not in {"original", "licensed", "public_domain"}]
    if invalid_assets:
        issues.append("Every asset needs a path and approved rights: original, licensed, or public_domain.")
    
    captions = manifest["captions"]
    if not isinstance(captions, str) or not Path(captions).is_file():
        issues.append("A captions file is required.")
    sources = manifest["sources"]
    if not isinstance(sources, list) or not sources:
        issues.append("At least one cited source is required.")
    if not str(manifest["reviewer"]).strip():
        issues.append("Reviewer identity is required.")
    if not isinstance(manifest["duration_seconds"], (int, float)) or manifest["duration_seconds"] <= 0:
        issues.append("Duration must be a positive number.")
    if not human_approval:
        issues.append("Human approval is required.")

    ready = not issues
    return {
        "ready_for_private_upload": ready,
        "human_approval": human_approval,
        "issues": issues,
        "status": "ready" if ready else "blocked",
    }

