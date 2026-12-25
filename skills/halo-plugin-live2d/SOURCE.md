# PluginLive2d Source

upstream: https://github.com/LIlGG/plugin-live2d
version: 2.2.0
versionSource: upstream stable tag v2.2.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginLive2d
haloPluginAliases: PluginLive2d, plugin-live2d, live2d
surfaces: script-injection, js-api, rest-api
sourceKind: github
lifecycle: active
sourceRef: v2.2.0
sourceCommit: 0d76ce917abcdc26592cc1d09acf288b23cca11a
documentation: https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/README.md
releaseHistory: https://github.com/LIlGG/plugin-live2d/releases
releaseNotes: https://github.com/LIlGG/plugin-live2d/releases/tag/v2.2.0
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.25.0
requiresHalo: >=2.25.0
requirementsEvidence: https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.2.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
