# auth-passkey Source
upstream: https://github.com/iLay1678/halo-plugin-auth-passkey
version: 2.0.0
versionSource: upstream stable release v2.0.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: auth-passkey
haloPluginAliases: auth-passkey, halo-plugin-auth-passkey
surfaces: login-template, auth-flow, rest-api
sourceKind: github
lifecycle: active
sourceRef: v2.0.0
sourceCommit: 7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf
documentation: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/README.md#api-%E6%96%87%E6%A1%A3
releaseHistory: https://github.com/iLay1678/halo-plugin-auth-passkey/releases
lastChecked: 2026-12-18
contractReference: contract.md
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.0.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: pinned manifest, release notes, login HTML injection, picker event bindings and WebAuthn request routes (source only, no runtime tests)
applicability: exact-baseline-only
latestRequiresHalo: >=2.26.0
historyReference: ../1.0.4/contract.md
releaseNotes: https://github.com/iLay1678/halo-plugin-auth-passkey/releases/tag/v2.0.0

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-26 when preparing update to 3.0.0. `lastChecked` preserves the prior source-check date.
