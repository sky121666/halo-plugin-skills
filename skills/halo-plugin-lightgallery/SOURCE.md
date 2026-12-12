# PluginLightGallery Source

upstream: https://github.com/halo-sigs/plugin-lightgallery
version: 1.2.1
versionSource: upstream git tag v1.2.1; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginLightGallery
haloPluginAliases: PluginLightGallery
surfaces: dom-selector, script-injection
sourceKind: github
lifecycle: active
sourceRef: v1.2.1
sourceCommit: d0fb02e0b78124bf3ddacf2f5958f34b3966c879
documentation: https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
releaseHistory: https://github.com/halo-sigs/plugin-lightgallery/releases
lastChecked: 2026-12-08
contractReference: references/contract.md
requiresHalo: >=2.10.0
requirementsEvidence: https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.2.1
knowledgeRevision: 2026-12-12.1
contentReviewedAt: 2026-09-22
reviewScope: theme-facing contract and cited docs; selected manifest/source checks; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
