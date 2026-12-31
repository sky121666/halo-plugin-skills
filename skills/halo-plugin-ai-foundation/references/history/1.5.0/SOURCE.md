# ai-foundation Source

upstream: https://github.com/halo-dev/plugin-ai-foundation
version: 1.5.0
versionSource: upstream stable tag v1.5.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: ai-foundation
haloPluginAliases: ai-foundation, plugin-ai-foundation
surfaces: availability-guard, js-api, rest-api, permission, plugin-sdk
sourceKind: github
lifecycle: active
sourceRef: v1.5.0
sourceCommit: 21979a1fc89124748d93ff8920a2248a4b446934
documentation: https://github.com/halo-dev/plugin-ai-foundation/blob/21979a1fc89124748d93ff8920a2248a4b446934/dev/zh-CN/README.md
releaseHistory: https://github.com/halo-dev/plugin-ai-foundation/releases
releaseNotes: https://github.com/halo-dev/plugin-ai-foundation/releases/tag/v1.5.0
lastChecked: 2026-12-20
contractReference: contract.md
historyReference: ../1.4.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-dev/plugin-ai-foundation/blob/21979a1fc89124748d93ff8920a2248a4b446934/app/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-ai-foundation/blob/21979a1fc89124748d93ff8920a2248a4b446934/app/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.0
knowledgeRevision: 2026-12-20.1
contentReviewedAt: 2026-12-20
reviewScope: fixed manifest, v1.4.0..v1.5.0 source diff, Halo 2.28 Console design-token/CSS-layer isolation and release notes; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-31 when preparing update to 1.6.0. `lastChecked` preserves the prior source-check date.
