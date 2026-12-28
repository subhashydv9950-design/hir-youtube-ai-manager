# YouTube official API setup

Use Google's official YouTube Data API and OAuth 2.0. Do not scrape YouTube or store credentials in git.

## 1. Google Cloud project

1. Create a project in Google Cloud Console.
2. Enable **YouTube Data API v3**.
3. Configure OAuth consent screen.
4. Create a Desktop application OAuth credential.
5. Download the client secret JSON.

For a channel you own, use the channel/Google account and add required test users while the app is in testing.

## 2. Local secrets

Keep these files outside the repository:

- `YOUTUBE_CLIENT_SECRETS_FILE=/absolute/path/client_secret.json`
- `YOUTUBE_TOKEN_FILE=/absolute/path/youtube-token.json`
- `HIR_APPROVED_PRIVATE_UPLOAD=true`

Install:

```powershell
py -m pip install -e ".[youtube]"
```

The integration intentionally creates **private** videos only. Public/listed/scheduled publishing remains a separate human-approved step.

## 3. Private upload

```powershell
$env:YOUTUBE_CLIENT_SECRETS_FILE="C:\secrets\client_secret.json"
$env:YOUTUBE_TOKEN_FILE="C:\secrets\youtube-token.json"
$env:HIR_APPROVED_PRIVATE_UPLOAD="true"
py -m hir_youtube_ai_manager --topic "How solar panels work" --private-youtube-upload "C:\videos\draft.mp4" --title "How solar panels work"
```

Remove `HIR_APPROVED_PRIVATE_UPLOAD` and rotate/revoke credentials when not in use.

## 5. Safe local preflight

Run this before OAuth/upload:

```powershell
py -m hir_youtube_ai_manager --youtube-check
```

It reports missing configuration and dependencies without printing secret file contents or tokens. Token and client-secret JSON files should remain outside the repository. The repository `.gitignore` includes common local credential filenames, but gitignore is not a security boundary—verify `git status` before every push.

### Testing sequence

1. Install `.[youtube]`.
2. Place the Google Desktop OAuth client JSON outside the repository.
3. Set `YOUTUBE_CLIENT_SECRETS_FILE` and `YOUTUBE_TOKEN_FILE`.
4. Run `--youtube-check`.
5. Run a private upload only with an existing, reviewed MP4 and `HIR_APPROVED_PRIVATE_UPLOAD=true`.
6. Confirm in YouTube Studio that the result is private, then revoke/remove temporary approval.

Do not set public/listed privacy in this integration. Any public publishing change requires a separate review and policy gate.

## 4. GitHub Actions

Do not put refresh tokens or client secrets directly in workflow YAML. Store only as GitHub Actions secrets and consider Actions cannot safely support interactive OAuth. Preferred production flow: authorized local OAuth once, encrypted secret/token handling, or a dedicated secure runner/service—not a shared public runner.
