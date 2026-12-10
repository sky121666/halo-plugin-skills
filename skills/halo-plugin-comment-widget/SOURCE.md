# PluginCommentWidget Source

upstream: https://github.com/halo-dev/plugin-comment-widget
version: 3.5.2
versionSource: upstream stable release v3.5.2; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginCommentWidget
haloPluginAliases: PluginCommentWidget
surfaces: template-tag, css-vars, permalink, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v3.5.2
sourceCommit: 60b794569167149f50110127b28fbc1d1c1f9a0c
documentation: https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/dev/theme-integration.md
haloTemplateTagDocs: https://docs.halo.run/developer-guide/theme/template-tag#halocomment
releaseHistory: https://github.com/halo-dev/plugin-comment-widget/releases
lastChecked: 2026-12-10
contractReference: references/contract.md
latestRequiresHalo: >=2.27.0
historyReference: references/history/3.5.1/contract.md
releaseNotes: https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.5.2
requiresHalo: >=2.27.0
requirementsEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.5.2
knowledgeRevision: 2026-12-10.1
contentReviewedAt: 2026-12-10
reviewScope: fixed manifest, v3.5.1..v3.5.2 source diff and reply moderation visible-count fix; no runtime or credential tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
