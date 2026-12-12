# steam Source

upstream: https://github.com/Tim0x0/halo-plugin-steam
version: 1.0.0
versionSource: upstream git tag v1.0.0 + Halo Store/GitHub release facts
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: steam
haloPluginAliases: halo-plugin-steam, steam, plugin-steam, PluginSteam
surfaces: route, template, finder, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.0
sourceCommit: 7bba0400405c50036acd64e807b586d93188c22e
documentation: https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/docs/usage-guide.md
apiDocumentation: https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/docs/steam-api-reference.md
releaseNotes: https://github.com/Tim0x0/halo-plugin-steam/releases/tag/v1.0.0
lastChecked: 2026-12-08
latestRequiresHalo: >=2.22.1
contractReference: references/contract.md
requiresHalo: >=2.22.1
requirementsEvidence: https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.0
knowledgeRevision: 2026-12-12.1
contentReviewedAt: 2026-09-22
reviewScope: theme-facing contract and cited docs; selected manifest/source checks; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
