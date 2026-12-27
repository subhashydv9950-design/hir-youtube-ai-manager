import argparse
import json
from pathlib import Path

from .pipeline import build_draft


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True)
    parser.add_argument("--output", default="artifacts/draft.json")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not args.dry_run:
        parser.error("--dry-run is required in this MVP")

    draft = build_draft(args.topic)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(draft, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(draft, indent=2, ensure_ascii=False))
    return 0

