# plugin-katex Source

upstream: https://github.com/halo-sigs/plugin-katex
version: 3.1.0
versionSource: upstream stable tag v3.1.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-katex
haloPluginAliases: plugin-katex, katex
surfaces: dom-selector, script-injection
sourceKind: github
lifecycle: active
sourceRef: v3.1.0
sourceCommit: aae823a1229a6183ca336a57382e9b72ea539467
documentation: https://github.com/halo-sigs/plugin-katex/blob/aae823a1229a6183ca336a57382e9b72ea539467/README.md
releaseHistory: https://github.com/halo-sigs/plugin-katex/releases
releaseNotes: https://github.com/halo-sigs/plugin-katex/releases/tag/v3.1.0
lastChecked: 2026-12-25
contractReference: contract.md
historyReference: ../3.0.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-katex/blob/aae823a1229a6183ca336a57382e9b72ea539467/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-katex/blob/aae823a1229a6183ca336a57382e9b72ea539467/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.1.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, v3.0.0..v3.1.0 diff, Halo >=2.28.0 migration, inline formula spacing styles and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2027-01-01 when preparing update to 3.1.1. `lastChecked` preserves the prior source-check date.
