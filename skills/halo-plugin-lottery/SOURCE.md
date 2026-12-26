# lottery Source

upstream: https://github.com/acanyo/plugin-lottery
version: 1.1.1
versionSource: upstream stable tag 1.1.1, fixed plugin.yaml and gradle.properties reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: lottery
haloPluginAliases: lottery, plugin-lottery
surfaces: script-injection, css-vars, color-scheme, rest-api
sourceKind: github
lifecycle: active
sourceRef: 1.1.1
sourceCommit: dbe66fcfbb6e2b254b12378bd03dedafd440066f
documentation: https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/README.md
releaseHistory: https://github.com/acanyo/plugin-lottery/releases
releaseNotes: https://github.com/acanyo/plugin-lottery/releases/tag/1.1.1
lastChecked: 2026-12-26
contractReference: references/contract.md
historyReference: references/history/1.1.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.1.1
knowledgeRevision: 2026-12-26.1
contentReviewedAt: 2026-12-26
reviewScope: fixed manifest, 1.1.0..1.1.1 security endpoint diff and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
