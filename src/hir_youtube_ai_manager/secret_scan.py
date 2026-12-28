"""Best-effort secret-pattern scanner for repository preflight."""

import re
from pathlib import Path

PATTERNS = {
    "github_token": r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b",
    "google_api_key": r"\bAIza[A-Za-z0-9_-]{20,}\b",
    "openai_api_key": r"\bsk-[A-Za-z0-9_-]{20,}\b",
    "private_key": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
}


def scan_text(text: str) -> list[str]:
    findings = []
    for name, pattern in PATTERNS.items():
        if re.search(pattern, text):
            findings.append(name)
    return findings


def scan_repository(root: str) -> list[dict]:
    root_path = Path(root)
    findings = []
    ignored_dirs = {".git", ".venv", "__pycache__", "node_modules"}
    for path in root_path.rglob("*"):
        if not path.is_file() or any(part in ignored_dirs for part in path.parts):
            continue
        if path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        kinds = scan_text(text)
        if kinds:
            findings.append({"path": str(path.relative_to(root_path)).replace("\\", "/"), "kinds": kinds})
    return findings
