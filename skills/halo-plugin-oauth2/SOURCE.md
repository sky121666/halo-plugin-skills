# plugin-oauth2 Source

upstream: https://github.com/halo-sigs/plugin-oauth2
version: 1.7.2
versionSource: upstream stable tag v1.7.2; fixed manifest, AuthProvider extensions and WebFilter source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-oauth2
haloPluginAliases: plugin-oauth2, oauth2
surfaces: login-template, auth-flow
sourceKind: github
lifecycle: active
sourceRef: v1.7.2
sourceCommit: 4e3443f2bf0711ea55a79f3327c9a0b173231a96
documentation: https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/README.md
releaseHistory: https://github.com/halo-sigs/plugin-oauth2/releases
releaseNotes: https://github.com/halo-sigs/plugin-oauth2/releases/tag/v1.7.2
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.20.0
requiresHalo: >=2.20.0
requirementsEvidence: https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.7.2
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, release notes, AuthProvider/Oauth2ClientRegistration extensions, and OAuth2 WebFilter source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
