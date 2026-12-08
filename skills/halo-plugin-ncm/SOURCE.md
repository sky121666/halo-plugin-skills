# plugin-ncm Source

upstream: https://github.com/sky121666/halo-plugin-ncm
version: 0.1.1
versionSource: upstream stable tag v0.1.1; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ncm
haloPluginAliases: plugin-ncm, halo-plugin-ncm
surfaces: route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api
sourceKind: github
lifecycle: active
sourceRef: v0.1.1
sourceCommit: 14dfa178eae647e444eb93bf7f59761d12e72678
documentation: https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md
releaseHistory: https://github.com/sky121666/halo-plugin-ncm/releases
releaseNotes: https://github.com/sky121666/halo-plugin-ncm/releases/tag/v0.1.1
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.27.0
requiresHalo: >=2.27.0
requirementsEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 0.1.1
knowledgeRevision: 2026-12-08.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
