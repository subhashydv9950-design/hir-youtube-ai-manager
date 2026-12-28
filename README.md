# hir-youtube-ai-manager

A policy-gated, GitHub Actions-first MVP for research and draft generation for an education/explainer YouTube channel.

## Safety model

- Default mode is dry-run.
- No YouTube credentials are stored in this repository.
- Publishing, comments, and monetization claims require explicit human approval.
- Generated content must be fact-checked and reviewed for copyright/reused-content risk.

## Run locally

```powershell
py -m pip install -e .[dev]
py -m hir_youtube_ai_manager --topic "How solar panels work" --dry-run
py -m pytest
```

## GitHub Actions

The scheduled workflow produces a draft artifact and never publishes or comments.

See [YouTube official API setup](docs/YOUTUBE_SETUP.md) for the private-upload OAuth skeleton.

