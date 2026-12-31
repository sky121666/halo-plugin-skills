# PluginPhotos Source

upstream: https://github.com/halo-sigs/plugin-photos
version: 2.2.0
versionSource: upstream git tag v2.2.0 + GitHub release facts
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginPhotos
haloPluginAliases: PluginPhotos
surfaces: route, template, finder, rest-api
sourceKind: github
lifecycle: active
sourceRef: v2.2.0
sourceCommit: a9e13f3414d6a969de0e53a288f4dcdb91576f9e
documentation: https://github.com/halo-sigs/plugin-photos/blob/a9e13f3414d6a969de0e53a288f4dcdb91576f9e/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-photos/blob/a9e13f3414d6a969de0e53a288f4dcdb91576f9e/api-docs/openapi/v3_0/photosApi.json
releaseNotes: https://github.com/halo-sigs/plugin-photos/releases/tag/v2.2.0
lastChecked: 2026-12-27
latestRequiresHalo: >=2.28.0
contractReference: contract.md
historyReference: ../2.1.2/contract.md
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-photos/blob/a9e13f3414d6a969de0e53a288f4dcdb91576f9e/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-photos/blob/a9e13f3414d6a969de0e53a288f4dcdb91576f9e/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.2.0
knowledgeRevision: 2026-12-27.1
contentReviewedAt: 2026-12-27
reviewScope: pinned manifest, v2.1.2..v2.2.0 diff, release notes, built-in photos/photo default templates, PhotoRouter template resolution, group model variable and OpenAPI language query parameter (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-30 when preparing update to 2.2.1. `lastChecked` preserves the prior source-check date.
