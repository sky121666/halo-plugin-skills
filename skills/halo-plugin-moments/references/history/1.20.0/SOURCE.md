# PluginMoments Source

upstream: https://github.com/halo-sigs/plugin-moments
version: 1.20.0
versionSource: upstream stable release v1.20.0; pinned manifest, theme/REST docs, OpenAPI, templates, router, finder, sitemap and localization manifest reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginMoments
haloPluginAliases: PluginMoments, plugin-moments
surfaces: route, template, finder, rest-api, rss-feed
sourceKind: github
lifecycle: active
sourceRef: v1.20.0
sourceCommit: 843ea1c7fc9164adacdbe1f0a3467e902eb58c92
documentation: https://github.com/halo-sigs/plugin-moments/blob/843ea1c7fc9164adacdbe1f0a3467e902eb58c92/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-moments/blob/843ea1c7fc9164adacdbe1f0a3467e902eb58c92/api-docs/openapi/v3_0/momentsApi.json
releaseNotes: https://github.com/halo-sigs/plugin-moments/releases/tag/v1.20.0
lastChecked: 2026-12-29
contractReference: contract.md
latestRequiresHalo: >=2.28.0
historyReference: ../1.19.0/contract.md
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-moments/blob/843ea1c7fc9164adacdbe1f0a3467e902eb58c92/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-moments/blob/843ea1c7fc9164adacdbe1f0a3467e902eb58c92/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.20.0
knowledgeRevision: 2026-12-29.1
contentReviewedAt: 2026-12-29
reviewScope: pinned manifest (Halo >=2.28.0, optional PluginSitemap), release notes, v1.19.0..v1.20.0 diff covering spec.emotion, spec.followUps, MomentRouter/MomentFinder multilingual projection, localization-manifest.yaml, MomentSitemapSource and i18n default templates (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-30 when preparing update to 1.20.1. `lastChecked` preserves the prior source-check date.
