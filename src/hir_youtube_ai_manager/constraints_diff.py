"""Compare two exact constraints snapshots."""

from pathlib import Path
import re


def parse_pins(path: str) -> dict[str, str]:
    pins = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^\s;]+)", line)
        if match:
            pins[match.group(1).lower()] = match.group(2)
    return pins


def constraints_diff(old_path: str, new_path: str) -> dict:
    old = parse_pins(old_path)
    new = parse_pins(new_path)
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(name for name in set(old) & set(new) if old[name] != new[name])
    return {
        "status": "review_required" if added or removed or changed else "unchanged",
        "added": added,
        "removed": removed,
        "changed": [{"name": name, "from": old[name], "to": new[name]} for name in changed],
    }
