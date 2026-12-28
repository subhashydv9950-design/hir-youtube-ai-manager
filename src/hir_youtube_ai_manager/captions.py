"""Generate WebVTT captions from simple timestamped narration records."""


def format_timestamp(seconds: float) -> str:
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.000"


def build_vtt(cues: list[dict]) -> str:
    lines = ["WEBVTT", ""]
    for index, cue in enumerate(cues, start=1):
        start = cue.get("start")
        end = cue.get("end")
        text = str(cue.get("text", "")).strip()
        if start is None or end is None or end < start or not text:
            raise ValueError("each cue requires start, end >= start, and text")
        lines.extend([str(index), f"{format_timestamp(start)} --> {format_timestamp(end)}", text, ""])
    return "\n".join(lines)

