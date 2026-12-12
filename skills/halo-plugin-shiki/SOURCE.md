# shiki Source

upstream: https://github.com/halo-sigs/plugin-shiki
version: 1.5.2
versionSource: upstream git tag v1.5.2 + GitHub release notes
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: shiki
haloPluginAliases: plugin-shiki, shiki
surfaces: code-dom, script-injection, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v1.5.2
sourceCommit: e55db72bf60c97338c97704dcf704cb4200f116f
documentation: https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/README.md
componentDocumentation: https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/packages/shiki-code-element/README.md
releaseNotes: https://github.com/halo-sigs/plugin-shiki/releases/tag/v1.5.2
lastChecked: 2026-12-08
latestRequiresHalo: >=2.26.0
contractReference: references/contract.md
historyReference: references/history/1.5.1/contract.md
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.2
knowledgeRevision: 2026-12-12.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, v1.5.1..v1.5.2 diff, packages module relocation and rewritten line-mark documentation; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
