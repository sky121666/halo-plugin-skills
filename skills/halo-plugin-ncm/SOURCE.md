# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 1.0.7
versionSource: upstream stable release v1.0.7, fixed manifest, release notes and theme-facing diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.7
sourceCommit: 6683c44465d14a06f1a82f29c2cff614b8670e15
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/6683c44465d14a06f1a82f29c2cff614b8670e15/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.7
lastChecked: 2026-12-21
contractReference: references/contract.md
historyReference: references/history/1.0.6/contract.md
latestRequiresHalo: >=2.28.1
requiresHalo: >=2.28.1
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/6683c44465d14a06f1a82f29c2cff614b8670e15/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/6683c44465d14a06f1a82f29c2cff614b8670e15/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.7
knowledgeRevision: 2026-12-21.1
contentReviewedAt: 2026-12-21
reviewScope: static review of fixed manifest, v1.0.6..v1.0.7 release and diff, Halo 2.28.1 requirement, OpenAPI client regeneration and unchanged frontstage/theme surfaces
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
