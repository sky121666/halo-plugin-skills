# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 1.0.12
versionSource: upstream stable release v1.0.12, fixed manifest, v1.0.11..v1.0.12 release notes and v1.0.10..v1.0.12 diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.12
sourceCommit: a2ba47c4baaa20b0f6432bb5acc1eeb3b36fbf28
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/a2ba47c4baaa20b0f6432bb5acc1eeb3b36fbf28/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.12
lastChecked: 2026-12-29
contractReference: contract.md
historyReference: ../1.0.10/contract.md
latestRequiresHalo: >=2.28.1
requiresHalo: >=2.28.1
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/a2ba47c4baaa20b0f6432bb5acc1eeb3b36fbf28/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/a2ba47c4baaa20b0f6432bb5acc1eeb3b36fbf28/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.12
knowledgeRevision: 2026-12-29.1
contentReviewedAt: 2026-12-29
reviewScope: static review of fixed manifest, v1.0.10..v1.0.12 releases and diff, musicFinder same-origin cover ticket signing fix, public API per-IP rate limiting, QQ Music v3.4.0 recommendation/HTML cleanup, Folia Web v0.8.6 Unicode cover placeholder and LRC timestamp fixes, and build dependency cleanup
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-31 when preparing update to 1.0.13. `lastChecked` preserves the prior source-check date.
