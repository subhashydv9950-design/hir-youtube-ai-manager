import argparse
import json
from pathlib import Path

from .analytics import analyze_metrics
from .community import triage_comment
from .pipeline import build_draft


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic")
    parser.add_argument("--output", default="artifacts/draft.json")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--private-youtube-upload")
    parser.add_argument("--title")
    parser.add_argument("--description", default="")
    parser.add_argument("--metrics-json")
    parser.add_argument("--comments-json")
    parser.add_argument("--cues-json")
    parser.add_argument("--render-assets")
    parser.add_argument("--render-captions")
    parser.add_argument("--render-output")
    parser.add_argument("--preflight")
    parser.add_argument("--approved", action="store_true")
    parser.add_argument("--youtube-check", action="store_true")
    parser.add_argument("--youtube-smoke-check")
    parser.add_argument("--run-id")
    args = parser.parse_args()

    if args.youtube_smoke_check:
        from .youtube import check_private_smoke
        print(json.dumps(check_private_smoke(args.youtube_smoke_check), indent=2))
        return 0

    if args.run_id:
        if not args.topic:
            parser.error("--topic is required with --run-id")
        from .orchestrator import create_run
        print(json.dumps(create_run(args.topic, args.run_id), indent=2, ensure_ascii=False))
        return 0

    if args.youtube_check:
        from .youtube import check_oauth_setup
        print(json.dumps(check_oauth_setup(), indent=2))
        return 0

    if args.preflight:
        from .preflight import preflight
        manifest = json.loads(Path(args.preflight).read_text(encoding="utf-8"))
        print(json.dumps(preflight(manifest, human_approval=args.approved), indent=2))
        return 0

    if args.render_assets or args.render_captions or args.render_output:
        if not (args.render_assets and args.render_captions and args.render_output):
            parser.error("--render-assets, --render-captions, and --render-output are required together")
        from .render import render_command
        print(json.dumps(render_command(args.render_assets, args.render_captions, args.render_output)))
        return 0

    if args.metrics_json:
        metrics = json.loads(Path(args.metrics_json).read_text(encoding="utf-8"))
        print(json.dumps(analyze_metrics(metrics), indent=2))
        return 0

    if args.comments_json:
        comments = json.loads(Path(args.comments_json).read_text(encoding="utf-8"))
        triage = [triage_comment(comment) for comment in comments]
        print(json.dumps(triage, indent=2))
        return 0

    if args.cues_json:
        from .captions import build_vtt
        cues = json.loads(Path(args.cues_json).read_text(encoding="utf-8"))
        print(build_vtt(cues))
        return 0

    if args.private_youtube_upload:
        if args.dry_run:
            parser.error("--dry-run cannot be combined with --private-youtube-upload")
        if not args.topic and not args.title:
            parser.error("--topic or --title is required for private upload")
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
    if not args.topic:
        parser.error("--topic is required for draft generation")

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

