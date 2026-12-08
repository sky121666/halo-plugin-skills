# PluginCommentWidget Source

upstream: https://github.com/halo-dev/plugin-comment-widget
version: 3.5.1
versionSource: upstream stable release v3.5.1; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginCommentWidget
haloPluginAliases: PluginCommentWidget
surfaces: template-tag, css-vars, permalink, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v3.5.1
sourceCommit: 46b91be1d5cbbbd0bb1720b65b322f599639c35f
documentation: https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/dev/theme-integration.md
haloTemplateTagDocs: https://docs.halo.run/developer-guide/theme/template-tag#halocomment
releaseHistory: https://github.com/halo-dev/plugin-comment-widget/releases
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.27.0
historyReference: references/history/3.5.0/contract.md
releaseNotes: https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.5.1
requiresHalo: >=2.27.0
requirementsEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.5.1
knowledgeRevision: 2026-12-08.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, v3.5.0..v3.5.1 source diff, URL pagination/SPA lifecycle and accessibility changes; no runtime or credential tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
