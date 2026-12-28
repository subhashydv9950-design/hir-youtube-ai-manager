"""FFmpeg render manifest and command helpers."""

from pathlib import Path


def render_command(asset: str, caption: str, output: str) -> list[str]:
    asset_path = Path(asset)
    caption_path = Path(caption)
    output_path = Path(output)
    if not asset_path.is_file():
        raise FileNotFoundError(asset)
    if not caption_path.is_file():
        raise FileNotFoundError(caption)
    if asset_path.suffix.lower() not in {".mp4", ".mov", ".mkv", ".jpg", ".png"}:
        raise ValueError("asset must be a supported video or image")
    if not output_path.suffix:
        raise ValueError("output needs a file extension")

    if asset_path.suffix.lower() in {".jpg", ".png"}:
        input_args = ["-loop", "1", "-t", "20", "-i", str(asset_path)]
    else:
        input_args = ["-i", str(asset_path)]

    return [
        "ffmpeg", *input_args,
        "-vf", f"subtitles={caption_path}:force_style='FontSize=22,PrimaryColour=&HFFFFFF&'",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest", str(output_path),
    ]

