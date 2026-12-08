# PluginHighlightJS Source

upstream: https://github.com/halo-sigs/plugin-highlightjs
version: 1.4.0
versionSource: upstream stable tag v1.4.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginHighlightJS
haloPluginAliases: PluginHighlightJS, plugin-highlightjs, highlightjs
surfaces: code-dom, script-injection, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v1.4.0
sourceCommit: ccfa480d6da12b36736f349d16f278488bfe47f8
documentation: https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/README.md
releaseHistory: https://github.com/halo-sigs/plugin-highlightjs/releases
releaseNotes: https://github.com/halo-sigs/plugin-highlightjs/releases/tag/v1.4.0
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.27.0
requiresHalo: >=2.27.0
requirementsEvidence: https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.4.0
knowledgeRevision: 2026-12-08.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
