# dishes Source

upstream: https://github.com/Avrinbai/halo-plugin-dishes
version: 1.0.5
versionSource: upstream stable tag v1.0.5; fixed manifest, SiteRouter, dishes.html and PublicApiController source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: dishes
haloPluginAliases: dishes, halo-plugin-dishes
surfaces: route, template, rest-api, permission
sourceKind: github
lifecycle: active
sourceRef: v1.0.5
sourceCommit: 9640471e5f05ebd1f80f2d338b02a251e21d42d5
documentation: https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/README.md
releaseHistory: https://github.com/Avrinbai/halo-plugin-dishes/releases
releaseNotes: https://github.com/Avrinbai/halo-plugin-dishes/releases/tag/v1.0.5
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.23.0
requiresHalo: >=2.23.0
requirementsEvidence: https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.5
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, README, SiteRouter, dishes.html, PersistentDishesFinder and PublicApiController source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
