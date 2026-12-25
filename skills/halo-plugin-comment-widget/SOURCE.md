# PluginCommentWidget Source

upstream: https://github.com/halo-dev/plugin-comment-widget
version: 3.6.0
versionSource: upstream stable release v3.6.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginCommentWidget
haloPluginAliases: PluginCommentWidget, plugin-comment-widget
surfaces: template-tag, css-vars, permalink, color-scheme, script-injection
sourceKind: github
lifecycle: active
sourceRef: v3.6.0
sourceCommit: daa4fcfd11b518c27c59bb30dea9cac00da452da
documentation: https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/dev/theme-integration.md
haloTemplateTagDocs: https://docs.halo.run/developer-guide/theme/template-tag#halocomment
releaseHistory: https://github.com/halo-dev/plugin-comment-widget/releases
lastChecked: 2026-12-20
contractReference: references/contract.md
latestRequiresHalo: >=2.28.0
historyReference: references/history/3.5.2/contract.md
releaseNotes: https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.6.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.6.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, v3.5.2..v3.6.0 source diff, Halo 2.28 baseline, dark-mode data-theme selector and mark highlight CSS variable; no runtime or credential tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
