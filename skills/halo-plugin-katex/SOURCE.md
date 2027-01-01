# plugin-katex Source

upstream: https://github.com/halo-sigs/plugin-katex
version: 3.1.1
versionSource: upstream stable tag v3.1.1; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-katex
haloPluginAliases: plugin-katex, katex
surfaces: dom-selector, script-injection
sourceKind: github
lifecycle: active
sourceRef: v3.1.1
sourceCommit: 82a76a654c72b95ce16b341050760dd281839daf
documentation: https://github.com/halo-sigs/plugin-katex/blob/82a76a654c72b95ce16b341050760dd281839daf/README.md
releaseHistory: https://github.com/halo-sigs/plugin-katex/releases
releaseNotes: https://github.com/halo-sigs/plugin-katex/releases/tag/v3.1.1
lastChecked: 2027-01-01
contractReference: references/contract.md
historyReference: references/history/3.1.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-katex/blob/82a76a654c72b95ce16b341050760dd281839daf/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-katex/blob/82a76a654c72b95ce16b341050760dd281839daf/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.1.1
knowledgeRevision: 2027-01-01.1
contentReviewedAt: 2027-01-01
reviewScope: fixed manifest, v3.1.0..v3.1.1 diff (inline_selector quote fix), Halo >=2.28.0 baseline and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
