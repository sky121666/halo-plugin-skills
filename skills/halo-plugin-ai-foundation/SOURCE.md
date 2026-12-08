# ai-foundation Source

upstream: https://github.com/halo-dev/plugin-ai-foundation
version: 1.4.0
versionSource: upstream stable tag v1.4.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: ai-foundation
haloPluginAliases: ai-foundation, plugin-ai-foundation
surfaces: availability-guard, js-api, rest-api, permission, plugin-sdk
sourceKind: github
lifecycle: active
sourceRef: v1.4.0
sourceCommit: 1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82
documentation: https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/dev/zh-CN/README.md
releaseHistory: https://github.com/halo-dev/plugin-ai-foundation/releases
releaseNotes: https://github.com/halo-dev/plugin-ai-foundation/releases/tag/v1.4.0
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.26.0
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/app/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/app/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.4.0
knowledgeRevision: 2026-12-08.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
