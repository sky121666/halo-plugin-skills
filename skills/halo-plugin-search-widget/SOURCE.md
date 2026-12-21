# PluginSearchWidget Source
upstream: https://github.com/halo-dev/plugin-search-widget
version: 1.8.0
versionSource: upstream stable release v1.8.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginSearchWidget
haloPluginAliases: PluginSearchWidget
surfaces: availability-guard, js-api, css-vars, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v1.8.0
sourceCommit: 064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2
documentation: https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
releaseHistory: https://github.com/halo-dev/plugin-search-widget/releases
lastChecked: 2026-12-18
contractReference: references/contract.md
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.8.0
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, modal reuse, Shadow DOM focus, scrollbar compensation and close behavior (source only, no runtime tests)
applicability: exact-baseline-only
latestRequiresHalo: >=2.26.0
historyReference: references/history/1.7.1/contract.md
releaseNotes: https://github.com/halo-dev/plugin-search-widget/releases/tag/v1.8.0

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
