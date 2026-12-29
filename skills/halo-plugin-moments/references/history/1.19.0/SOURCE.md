# PluginMoments Source

upstream: https://github.com/halo-sigs/plugin-moments
version: 1.19.0
versionSource: upstream stable release v1.19.0; manifest and relevant documentation reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginMoments
haloPluginAliases: PluginMoments, plugin-moments
surfaces: route, template, finder, rest-api, rss-feed
sourceKind: github
lifecycle: active
sourceRef: v1.19.0
sourceCommit: 0f631c3f6ab9526c656b4210cb00014ff41bf9c6
documentation: https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/api-docs/openapi/v3_0/momentsApi.json
releaseNotes: https://github.com/halo-sigs/plugin-moments/releases/tag/v1.19.0
lastChecked: 2026-12-18
contractReference: contract.md
latestRequiresHalo: >=2.26.0
historyReference: ../1.18.0/contract.md
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.19.0
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, conditional RSS integration, permanent legacy redirect and tag paging (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-29 when preparing update to 1.20.0. `lastChecked` preserves the prior source-check date.
