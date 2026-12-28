# Security policy

## Reporting a vulnerability

Do not publicly disclose a suspected vulnerability before it is reviewed.

1. Open a private security advisory from the repository's **Security → Advisories** page.
2. Include affected component, reproduction steps, impact, and any safe evidence.
3. Remove secrets, tokens, OAuth data and personal data from reports.

The maintainer will acknowledge reports as capacity permits and coordinate a response where possible.

## Supported scope

- Repository code and GitHub Actions workflows.
- Local OAuth/credential handling.
- Upload, comment, provider-routing and policy-gate implementations.

Third-party services remain governed by their own security policies.

## Safe deployment

- Never commit credentials or OAuth tokens.
- Keep public publishing/commenting disabled until explicit human approval and rights review.
- Rotate credentials immediately if exposed.
- Report suspected provider abuse or unauthorized account activity to the provider.

