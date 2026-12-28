# Release process

## Scope

Use this process for repository releases, not live YouTube uploads or public publishing.

## Before release

- Security, secret, dependency and constraints workflows pass.
- Action references are immutable full SHAs.
- Constraints validation passes on supported Python/runtime versions.
- Changelog entries identify behavior and policy changes.
- No credentials, OAuth tokens or private channel data are included.
- YouTube upload/comment/monetization changes have human rights/policy review.

## Release checklist

1. Open a release PR against `main`.
2. Record user-visible changes in `CHANGELOG.md`.
3. Confirm required checks and independent approval.
4. Merge only after all required checks and review are complete.
5. Tag and publish using a documented, reviewed release version.
6. Monitor workflow and security alerts after release.

## Rollback

- Prefer a reviewed revert PR over direct force-push.
- Suspend publishing/comment integrations if a release affects policy gates.
- Revoke or rotate exposed credentials immediately.

