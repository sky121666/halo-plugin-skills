# ai-foundation Source

upstream: https://github.com/halo-dev/plugin-ai-foundation
version: 1.6.0
versionSource: upstream stable tag v1.6.0; fixed manifest, release notes and v1.5.0..v1.6.0 diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: ai-foundation
haloPluginAliases: ai-foundation, plugin-ai-foundation
surfaces: availability-guard, js-api, rest-api, permission, plugin-sdk
sourceKind: github
lifecycle: active
sourceRef: v1.6.0
sourceCommit: 4c772b582d977394d116c3e1a49bb3a679ad84a0
documentation: https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/dev/zh-CN/README.md
releaseHistory: https://github.com/halo-dev/plugin-ai-foundation/releases
releaseNotes: https://github.com/halo-dev/plugin-ai-foundation/releases/tag/v1.6.0
lastChecked: 2026-12-31
contractReference: references/contract.md
historyReference: references/history/1.5.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/app/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/app/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.6.0
knowledgeRevision: 2026-12-31.1
contentReviewedAt: 2026-12-31
reviewScope: fixed manifest, v1.5.0..v1.6.0 source diff (OpenCode Zen/Go providers, model sync diff/batch APIs, SDK stream/reducer/partial-JSON fixes, RAG/UI Message API fixes, FreeBSD SQLite restore, console layout) and release notes; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
