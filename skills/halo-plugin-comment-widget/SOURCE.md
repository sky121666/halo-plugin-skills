# PluginCommentWidget Source

upstream: https://github.com/halo-dev/plugin-comment-widget
version: 3.5.0
versionSource: upstream stable release v3.5.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginCommentWidget
haloPluginAliases: PluginCommentWidget
surfaces: template-tag, css-vars, permalink, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v3.5.0
sourceCommit: 82cf890f94821589e4231fb7fa874aee3ec48c76
documentation: https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/dev/theme-integration.md
haloTemplateTagDocs: https://docs.halo.run/developer-guide/theme/template-tag#halocomment
releaseHistory: https://github.com/halo-dev/plugin-comment-widget/releases
lastChecked: 2026-11-06
contractReference: references/contract.md
latestRequiresHalo: >=2.27.0
historyReference: references/history/3.3.2/contract.md
releaseNotes: https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.5.0
requiresHalo: >=2.27.0
requirementsEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.5.0
knowledgeRevision: 2026-11-06.1
contentReviewedAt: 2026-11-06
reviewScope: fixed manifest, release changes and affected theme/API source; no runtime or credential tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
