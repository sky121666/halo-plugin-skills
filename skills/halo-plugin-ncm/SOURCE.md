# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 1.0.6
versionSource: upstream stable release v1.0.6, fixed manifest, release notes and theme-facing diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.6
sourceCommit: a3a86577c72a0b0f1f940745e58fdd77a528f377
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/a3a86577c72a0b0f1f940745e58fdd77a528f377/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.6
lastChecked: 2026-12-20
contractReference: references/contract.md
historyReference: references/history/1.0.5/contract.md
latestRequiresHalo: >=2.27.0
requiresHalo: >=2.27.0
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/a3a86577c72a0b0f1f940745e58fdd77a528f377/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/a3a86577c72a0b0f1f940745e58fdd77a528f377/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.6
knowledgeRevision: 2026-12-20.1
contentReviewedAt: 2026-12-20
reviewScope: static review of fixed manifest, v1.0.5..v1.0.6 release and diff, article card disabled-page fallback, dark-mode CSS parity, SSR meta dedup, live stream auth refresh and multi-provider stability
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
