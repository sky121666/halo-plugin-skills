# PluginSitemap Source

upstream: https://github.com/halo-dev/plugin-sitemap
version: 1.4.0
versionSource: upstream stable tag v1.4.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginSitemap
haloPluginAliases: PluginSitemap, plugin-sitemap, sitemap
surfaces: route, plugin-sdk
sourceKind: github
lifecycle: active
sourceRef: v1.4.0
sourceCommit: 0d2a67e6f61a5c98a8dbae19af544481c3ab40c0
documentation: https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/docs/developer.md
releaseHistory: https://github.com/halo-dev/plugin-sitemap/releases
releaseNotes: https://github.com/halo-dev/plugin-sitemap/releases/tag/v1.4.0
lastChecked: 2026-12-25
contractReference: contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.4.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-30 when preparing update to 1.5.0. `lastChecked` preserves the prior source-check date.
