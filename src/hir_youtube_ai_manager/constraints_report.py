"""Parse constraints and produce a bounded refresh review report."""

from pathlib import Path
import re


def parse_constraints(path: str) -> list[dict]:
    lines = [
        line.strip()
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    records = []
    for line in lines:
        match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^\s;]+)", line)
        if not match:
            records.append({"requirement": line, "status": "unsupported_format"})
        else:
            records.append({"name": match.group(1), "pinned": match.group(2), "status": "pinned"})
    return records


def constraints_report(path: str) -> dict:
    records = parse_constraints(path)
    unsupported = [record for record in records if record["status"] != "pinned"]
    return {
        "status": "review_required" if unsupported else "valid",
        "pinned_count": sum(record["status"] == "pinned" for record in records),
        "unsupported": unsupported,
        "refresh_policy": "Test in constraints-validation before replacing pins.",
        "hash_policy": "Use platform/Python-specific wheel hashes only after trusted index metadata is captured.",
    }
