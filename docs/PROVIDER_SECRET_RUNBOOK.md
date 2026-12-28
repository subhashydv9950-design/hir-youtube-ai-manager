# Provider secret runbook

Repository Actions secrets should be configured only for providers the channel is authorized to use.

## GitHub Actions

Open: **Repository → Settings → Secrets and variables → Actions → New repository secret**.

| Secret | Purpose | Default |
|---|---|---|
| `OPENAI_API_KEY` | Optional read-only external provider probe | unset |
| `GEMINI_API_KEY` | Optional read-only external provider probe | unset |

Never paste a secret into:

- repository files or pull-request descriptions;
- workflow `run:` logs;
- uploaded artifacts;
- issues or documentation.

Use dedicated keys, provider spending limits, minimum required scopes and expiration/rotation reminders.

## External provider activation

1. Confirm provider terms, data handling and API eligibility.
2. Create a dedicated provider key in its console.
3. Add the key to GitHub Actions repository secrets.
4. Run the Provider health probes workflow.
5. Review only presence/status output and rotate on unexpected health/auth/quota changes.

## YouTube OAuth

YouTube OAuth refresh/client secrets should not be added to public GitHub Actions unless a reviewed secure-runner threat model is used.

Preferred:

1. Create a Google Cloud Desktop OAuth client.
2. Keep client JSON outside the repository.
3. Run OAuth locally once.
4. Keep the refresh/token file outside the repository and restrict filesystem access.
5. Set `YOUTUBE_CLIENT_SECRETS_FILE`, `YOUTUBE_TOKEN_FILE` and explicit private-upload approval only for reviewed local runs.
6. Revoke/rotate credentials after testing or exposure.

## Revocation

- Remove compromised secrets immediately.
- Rotate keys/tokens, update local secure copies and rerun health probes.
- Revoke YouTube OAuth access in Google account security.
- Check provider usage/billing for unexpected activity.

## Gemini HTTP 400

Do not paste the API key or full response containing sensitive request details into chat or issues.

Owner/provider-console checks:

1. Confirm `GEMINI_API_KEY` is a Gemini/Generative Language API key, not a YouTube OAuth client/refresh token.
2. Confirm Generative Language API is enabled for the key project.
3. Review API key restrictions and allowed APIs/services.
4. Confirm account/project/billing/quota/region eligibility.
5. If uncertain, create a dedicated restricted key and update the repository secret through GitHub UI.
6. If exposed, revoke/rotate and rerun provider health.
