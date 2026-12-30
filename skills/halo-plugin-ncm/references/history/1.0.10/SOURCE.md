# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 1.0.10
versionSource: upstream stable release v1.0.10, fixed manifest, release notes and v1.0.9..v1.0.10 diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.10
sourceCommit: f0818067459e907156945ffc1673d23312139a0a
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/f0818067459e907156945ffc1673d23312139a0a/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.10
lastChecked: 2026-12-25
contractReference: contract.md
historyReference: ../1.0.9/contract.md
latestRequiresHalo: >=2.28.1
requiresHalo: >=2.28.1
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/f0818067459e907156945ffc1673d23312139a0a/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/f0818067459e907156945ffc1673d23312139a0a/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.10
knowledgeRevision: 2026-12-25.2
contentReviewedAt: 2026-12-25
reviewScope: static review of fixed manifest, v1.0.9..v1.0.10 release and diff, unified article card CSS selector, mini-player Safari/status/observer fixes, Folia bfcache/darkIcon/AI auth sync, musicFinder searchTracks audience gate and legacy route rate limiting
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-29 when preparing update to 1.0.12. `lastChecked` preserves the prior source-check date.
