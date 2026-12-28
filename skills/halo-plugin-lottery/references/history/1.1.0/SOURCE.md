# lottery Source

upstream: https://github.com/acanyo/plugin-lottery
version: 1.1.0
versionSource: upstream stable tag 1.1.0, fixed plugin.yaml and gradle.properties reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: lottery
haloPluginAliases: lottery, plugin-lottery
surfaces: script-injection, css-vars, color-scheme, rest-api
sourceKind: github
lifecycle: active
sourceRef: 1.1.0
sourceCommit: 1ee85d8430b7631189f333f2e367e59effae422d
documentation: https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/README.md
releaseHistory: https://github.com/acanyo/plugin-lottery/releases
releaseNotes: https://github.com/acanyo/plugin-lottery/releases/tag/1.1.0
lastChecked: 2026-12-22
contractReference: contract.md
historyReference: ../1.0.2/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.1.0
knowledgeRevision: 2026-12-22.1
contentReviewedAt: 2026-12-22
reviewScope: fixed manifest, 1.0.2..1.1.0 diff, Halo 2.28 ESM/CSS-layer console adaptation and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-26 when preparing update to 1.1.1. `lastChecked` preserves the prior source-check date.
