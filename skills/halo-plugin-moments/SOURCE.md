# PluginMoments Source

upstream: https://github.com/halo-sigs/plugin-moments
version: 1.20.1
versionSource: upstream stable release v1.20.1; pinned manifest, release notes and v1.20.0..v1.20.1 diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginMoments
haloPluginAliases: PluginMoments, plugin-moments
surfaces: route, template, finder, rest-api, rss-feed
sourceKind: github
lifecycle: active
sourceRef: v1.20.1
sourceCommit: 8b6231a6ce77b27d8bcbc39f4f36656aa507a725
documentation: https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/api-docs/openapi/v3_0/momentsApi.json
releaseNotes: https://github.com/halo-sigs/plugin-moments/releases/tag/v1.20.1
lastChecked: 2026-12-30
contractReference: references/contract.md
latestRequiresHalo: >=2.28.0
historyReference: references/history/1.20.0/contract.md
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.20.1
knowledgeRevision: 2026-12-30.1
contentReviewedAt: 2026-12-30
reviewScope: pinned manifest (Halo >=2.28.0), release notes, v1.20.0..v1.20.1 diff (console dashboard composer widget and per-moment inline comment cache isolation; zero frontstage/theme interface changes) (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
