# lottery Source

upstream: https://github.com/acanyo/plugin-lottery
version: 1.0.2
versionSource: upstream stable tag 1.0.2 and release JAR plugin.yaml; gradle.properties at the tag still declares 1.0.1-rc1
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: lottery
haloPluginAliases: lottery, plugin-lottery
surfaces: script-injection, css-vars, color-scheme, rest-api
sourceKind: github
lifecycle: active
sourceRef: 1.0.2
sourceCommit: c4e5d29fc7fc82b8de48df1a54c9f74033165d91
documentation: https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/README.md
releaseHistory: https://github.com/acanyo/plugin-lottery/releases
releaseNotes: https://github.com/acanyo/plugin-lottery/releases/tag/1.0.2
lastChecked: 2026-12-13
contractReference: contract.md
latestRequiresHalo: >=2.22.0
requiresHalo: >=2.22.0
requirementsEvidence: https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.2
knowledgeRevision: 2026-12-13.1
contentReviewedAt: 2026-12-13
reviewScope: release JAR manifest, fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-21 when preparing update to 1.1.0. `lastChecked` preserves the prior source-check date.
