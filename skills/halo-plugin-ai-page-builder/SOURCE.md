# ai-page-builder Source

upstream: https://github.com/halo-dev/plugin-ai-page-builder
version: 1.4.0
versionSource: upstream stable tag v1.4.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: ai-page-builder
haloPluginAliases: ai-page-builder, plugin-ai-page-builder
surfaces: route, template, permission
sourceKind: github
lifecycle: active
sourceRef: v1.4.0
sourceCommit: adb6d1fdce0eec349828196d7e846af02b6bd563
documentation: https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/README.md
releaseHistory: https://github.com/halo-dev/plugin-ai-page-builder/releases
releaseNotes: https://github.com/halo-dev/plugin-ai-page-builder/releases/tag/v1.4.0
lastChecked: 2026-12-25
contractReference: references/contract.md
historyReference: references/history/1.3.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.4.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, v1.3.0..v1.4.0 diff, optional PluginSitemap sitemap-source integration and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
