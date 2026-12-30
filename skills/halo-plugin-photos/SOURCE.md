# PluginPhotos Source

upstream: https://github.com/halo-sigs/plugin-photos
version: 2.2.1
versionSource: upstream git tag v2.2.1 + GitHub release facts
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginPhotos
haloPluginAliases: PluginPhotos
surfaces: route, template, finder, rest-api
sourceKind: github
lifecycle: active
sourceRef: v2.2.1
sourceCommit: c834c34a43fbd1075085ba5fd621de70026570d1
documentation: https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/api-docs/openapi/v3_0/photosApi.json
releaseNotes: https://github.com/halo-sigs/plugin-photos/releases/tag/v2.2.1
lastChecked: 2026-12-30
latestRequiresHalo: >=2.28.0
contractReference: references/contract.md
historyReference: references/history/2.2.0/contract.md
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.2.1
knowledgeRevision: 2026-12-30.1
contentReviewedAt: 2026-12-30
reviewScope: pinned manifest, v2.2.0..v2.2.1 diff (console grid/table external thumbnail error fallback and tag badge size fix; zero frontstage/theme interface changes), release notes (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
