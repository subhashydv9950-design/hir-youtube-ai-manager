# FFmpeg render skeleton

This repository provides render-command generation only. Rendering requires local FFmpeg and properly licensed/local assets.

## Install

- Download FFmpeg or install a trusted package manager distribution.
- Ensure `ffmpeg` is in `PATH`.
- Use original assets or assets with licenses permitting your intended use.

## Command

```powershell
py -m hir_youtube_ai_manager --render-assets C:\assets\licensed.mp4 --render-captions C:\assets\captions.vtt --render-output C:\renders\draft.mp4
```

The command output is a JSON-encoded FFmpeg argument list. Execute it only after reviewing rights, captions, and content; a future runner should validate output duration, audio, and subtitle encoding before upload.
