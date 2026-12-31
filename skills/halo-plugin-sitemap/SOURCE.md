# PluginSitemap Source

upstream: https://github.com/halo-dev/plugin-sitemap
version: 1.5.0
versionSource: upstream stable tag v1.5.0; fixed manifest, ProductSitemapSource and theme/SDK docs reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginSitemap
haloPluginAliases: PluginSitemap, plugin-sitemap, sitemap
surfaces: route, plugin-sdk
sourceKind: github
lifecycle: active
sourceRef: v1.5.0
sourceCommit: 3b39856ecb44c152c1f91574532ae5167b2f5d80
documentation: https://github.com/halo-dev/plugin-sitemap/blob/3b39856ecb44c152c1f91574532ae5167b2f5d80/docs/developer.md
releaseHistory: https://github.com/halo-dev/plugin-sitemap/releases
releaseNotes: https://github.com/halo-dev/plugin-sitemap/releases/tag/v1.5.0
lastChecked: 2026-12-30
contractReference: references/contract.md
historyReference: references/history/1.4.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-dev/plugin-sitemap/blob/3b39856ecb44c152c1f91574532ae5167b2f5d80/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-sitemap/blob/3b39856ecb44c152c1f91574532ae5167b2f5d80/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.0
knowledgeRevision: 2026-12-30.1
contentReviewedAt: 2026-12-30
reviewScope: pinned manifest, v1.4.0..v1.5.0 diff (built-in Halo Pro products SitemapSource via LocalizableDataSource and reserved name products), release notes and developer docs; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
