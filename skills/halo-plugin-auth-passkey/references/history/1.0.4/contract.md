# auth-passkey Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `auth-passkey` |
| Documentation baseline | `1.0.4` |
| Source | `https://github.com/iLay1678/halo-plugin-auth-passkey` |
| Evidence | Git tag `v1.0.4` at commit `7d7585b`; the pinned README contains the registration, authentication, and credential-management API tutorial |
| Skill policy | `report-only` |

## Theme Contract

- Feature scope: Passkey/WebAuthn passwordless authentication.
- Requirements: Halo `>=2.22.5` (the v1.0.4 manifest is stricter than the README), Java 21+, modern browsers, HTTPS except localhost development.
- User flows: enable authentication method, bind Passkey in user center, log in with Passkey, manage/delete Passkeys.
- API base path: `/apis/api.passkey.halo.run/v1alpha1`.
- Theme caveat: only customize login/auth UI when the theme actually owns those surfaces; otherwise treat this as a compatibility baseline rather than a visual theme contract.

## Validation

- Check HTTPS context, localhost development exception, browser support, and failure states.
- Check bind, login, remember-me, delete, and fallback password login flows if the theme changes auth pages.
- Do not expose credential IDs, account identifiers, or login logs in public theme output.
- If raising the baseline, inspect release notes and auth API changes before updating `SOURCE.md`.

## Sources

- API and usage guide (`v1.0.4`): https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7d7585b70d51080e660f13f0cca5e87ea7a1291e/README.md#api-%E6%96%87%E6%A1%A3
- Releases: https://github.com/iLay1678/halo-plugin-auth-passkey/releases
- WebAuthn Level 2: https://www.w3.org/TR/webauthn-2/

历史勘误（2026-11-06）：本快照表格的短提交号 `7d7585b` 与当时 SOURCE.md 不一致；来源记录及全文链接使用的 `7d7585b70d51080e660f13f0cca5e87ea7a1291e` 为该历史说明的固定依据。未据此声称旧版本重新实测。
