# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 1.0.9
versionSource: upstream stable release v1.0.9, fixed manifest, release notes and v1.0.6..v1.0.9 diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.9
sourceCommit: f390f0e09fe73a92f452baf660da78cfa802b31e
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/f390f0e09fe73a92f452baf660da78cfa802b31e/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.9
lastChecked: 2026-12-22
contractReference: references/contract.md
historyReference: references/history/1.0.6/contract.md
latestRequiresHalo: >=2.28.1
requiresHalo: >=2.28.1
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/f390f0e09fe73a92f452baf660da78cfa802b31e/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/f390f0e09fe73a92f452baf660da78cfa802b31e/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.9
knowledgeRevision: 2026-12-22.1
contentReviewedAt: 2026-12-22
reviewScope: static review of fixed manifest, v1.0.6..v1.0.9 releases and diff, Halo >=2.28.1 baseline, NetEase Cookie import and in-place rebind, Halo native binding-expiry notification, and frontstage/theme parity
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
