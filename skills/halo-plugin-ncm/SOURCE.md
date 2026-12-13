# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 1.0.4
versionSource: upstream stable release v1.0.4, fixed manifest, release notes and theme-facing diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.4
sourceCommit: 1db62390904195738683f3ebd16f6a84aae18e42
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.4
lastChecked: 2026-12-13
contractReference: references/contract.md
historyReference: references/history/1.0.2/contract.md
latestRequiresHalo: >=2.27.0
requiresHalo: >=2.27.0
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.4
knowledgeRevision: 2026-12-13.1
contentReviewedAt: 2026-12-13
reviewScope: static review of fixed manifest, v1.0.3 and v1.0.4 releases, routes, Finder, head injection, player SDK, card styles and REST sync protocol
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
