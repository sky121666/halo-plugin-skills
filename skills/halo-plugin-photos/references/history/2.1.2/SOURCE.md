# PluginPhotos Source

upstream: https://github.com/halo-sigs/plugin-photos
version: 2.1.2
versionSource: upstream git tag v2.1.2 + GitHub/Halo Store release facts
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginPhotos
haloPluginAliases: PluginPhotos
surfaces: route, template, finder, rest-api
sourceKind: github
lifecycle: active
sourceRef: v2.1.2
sourceCommit: 64e3b2faf38e265e52666d76b96452254dbfa5a0
documentation: https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/api-docs/openapi/v3_0/photosApi.json
releaseNotes: https://github.com/halo-sigs/plugin-photos/releases/tag/v2.1.2
lastChecked: 2026-12-18
latestRequiresHalo: >=2.22.0
contractReference: contract.md
requiresHalo: >=2.22.0
requirementsEvidence: https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.1.2
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, list title resolution, group redirects and neighbor window (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-27 when preparing update to 2.2.0. `lastChecked` preserves the prior source-check date.
