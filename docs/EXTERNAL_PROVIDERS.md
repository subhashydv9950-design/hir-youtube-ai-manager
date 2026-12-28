# External provider setup

This project supports optional read-only health probes for OpenAI and Gemini. Live providers remain disabled until a secret is configured and policy review is complete.

## GitHub Actions secrets

Repository **Settings → Secrets and variables → Actions → New repository secret**:

- `OPENAI_API_KEY`
- `GEMINI_API_KEY`

`HIR_YOUTUBE_AI` is supported as a temporary Gemini key alias when it was deliberately created for Gemini. `GEMINI_API_KEY` takes precedence when both names are configured.

Only add providers you are authorized to use and review their data-processing, retention and API terms. Do not place secret values in workflow YAML, source, issues, logs or artifacts.

## Recommended minimums

- Use dedicated/limited API keys, not account passwords or broad admin credentials.
- Set provider-side spending/budget limits and expiration/rotation reminders.
- Restrict repository and environment access to required owners.
- Store YouTube OAuth secrets locally or in a protected secure runner, not in public GitHub Actions.
- Remove keys immediately if exposed.

## Provider behavior

- Missing credential: probe blocked/manual queue.
- Valid credential: read-only endpoint probe where supported.
- 429/quota: cooldown/manual fallback.
- Auth failure: manual queue; do not silently retry.
- Timeout/server error: bounded retry then fallback.

The workflow artifacts contain only provider presence/status names, never secret values.

