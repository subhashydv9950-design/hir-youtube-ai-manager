import argparse
import json
from pathlib import Path

from .pipeline import build_draft


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True)
    parser.add_argument("--output", default="artifacts/draft.json")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--private-youtube-upload")
    parser.add_argument("--title")
    parser.add_argument("--description", default="")
    args = parser.parse_args()

    if args.private_youtube_upload:
        if args.dry_run:
            parser.error("--dry-run cannot be combined with --private-youtube-upload")
        from .youtube import upload_private
        result = upload_private(
            args.private_youtube_upload,
            args.title or args.topic,
            args.description,
        )
        print(json.dumps(result, indent=2))
        return 0

    if not args.dry_run:
        parser.error("--dry-run is required unless explicitly uploading a private video")

    draft = build_draft(args.topic)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(draft, indent=2, ensure_ascii=False), encoding="utf-8")
    approval = output.with_name("approval.md")
    approval.write_text(
        "# Approval required\n\n"
        f"- Topic: {draft['topic']}\n"
        "- Status: Draft only; no upload or comments are authorized.\n"
        "- Review research sources, copyright/reuse risk, claims, thumbnail, and metadata.\n"
        "- Approve by editing this issue or adding an explicit repository owner approval label/comment.\n",
        encoding="utf-8",
    )
    print(json.dumps(draft, indent=2, ensure_ascii=False))
    return 0

