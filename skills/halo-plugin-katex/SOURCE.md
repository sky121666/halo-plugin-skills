# plugin-katex Source

upstream: https://github.com/halo-sigs/plugin-katex
version: 3.0.0
versionSource: upstream stable tag v3.0.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-katex
haloPluginAliases: plugin-katex, katex
surfaces: dom-selector, script-injection
sourceKind: github
lifecycle: active
sourceRef: v3.0.0
sourceCommit: 07c18d120c43dd680390aebe112bd7c6a9565278
documentation: https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/README.md
releaseHistory: https://github.com/halo-sigs/plugin-katex/releases
releaseNotes: https://github.com/halo-sigs/plugin-katex/releases/tag/v3.0.0
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.22.2
requiresHalo: >=2.22.2
requirementsEvidence: https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.0.0
knowledgeRevision: 2026-12-12.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
