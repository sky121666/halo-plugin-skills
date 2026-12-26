# auth-passkey Source
upstream: https://github.com/iLay1678/halo-plugin-auth-passkey
version: 3.0.0
versionSource: upstream stable release v3.0.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: auth-passkey
haloPluginAliases: auth-passkey, halo-plugin-auth-passkey
surfaces: login-template, auth-flow, rest-api
sourceKind: github
lifecycle: active
sourceRef: v3.0.0
sourceCommit: d75964e6b843be76a2e576e41597825db64a6c37
documentation: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/README.md#api-%E6%96%87%E6%A1%A3
releaseHistory: https://github.com/iLay1678/halo-plugin-auth-passkey/releases
lastChecked: 2026-12-26
contractReference: references/contract.md
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.0.0
knowledgeRevision: 2026-12-26.1
contentReviewedAt: 2026-12-26
reviewScope: pinned manifest, release notes, v2.0.0..v3.0.0 diff, login HTML/CSS-layer template, picker event bindings and WebAuthn request routes (source only, no runtime tests)
applicability: exact-baseline-only
latestRequiresHalo: >=2.28.0
historyReference: references/history/2.0.0/contract.md
releaseNotes: https://github.com/iLay1678/halo-plugin-auth-passkey/releases/tag/v3.0.0

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
