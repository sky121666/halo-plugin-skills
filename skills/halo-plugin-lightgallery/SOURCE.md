# PluginLightGallery Source

upstream: https://github.com/halo-sigs/plugin-lightgallery
version: 1.2.1
versionSource: upstream git tag v1.2.1; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginLightGallery
haloPluginAliases: PluginLightGallery, plugin-lightgallery
surfaces: dom-selector, script-injection
sourceKind: github
lifecycle: active
sourceRef: v1.2.1
sourceCommit: d0fb02e0b78124bf3ddacf2f5958f34b3966c879
documentation: https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
releaseHistory: https://github.com/halo-sigs/plugin-lightgallery/releases
releaseNotes: https://github.com/halo-sigs/plugin-lightgallery/releases/tag/v1.2.1
lastChecked: 2026-12-18
contractReference: references/contract.md
requiresHalo: >=2.10.0
requirementsEvidence: https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.2.1
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: pinned manifest, release notes, post and page selectors, route patterns and lazy image source (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
