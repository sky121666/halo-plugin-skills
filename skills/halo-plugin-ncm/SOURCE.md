# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 1.0.13
versionSource: upstream stable release v1.0.13, fixed manifest, release notes and v1.0.12..v1.0.13 diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.0.13
sourceCommit: 77131e2e4f0eb8a2b162accfda9a44c7ac0484f1
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.13
lastChecked: 2026-12-31
contractReference: references/contract.md
historyReference: references/history/1.0.12/contract.md
latestRequiresHalo: >=2.28.1
requiresHalo: >=2.28.1
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.13
knowledgeRevision: 2026-12-31.1
contentReviewedAt: 2026-12-31
reviewScope: static review of fixed manifest, v1.0.12..v1.0.13 release and diff (57 defect fixes incl. 10 P1 across routing, account pool, QQ, Folia adapters and mini-player listeners, plus dead-code cleanup; zero UI/contract changes)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
