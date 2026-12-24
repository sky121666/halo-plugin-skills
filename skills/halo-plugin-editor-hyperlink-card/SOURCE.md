# editor-hyperlink-card Source

upstream: https://github.com/halo-sigs/plugin-editor-hyperlink-card
version: 1.10.0
versionSource: upstream stable release v1.10.0, fixed manifest, release notes and v1.9.2..v1.10.0 diff reviewed
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: editor-hyperlink-card
haloPluginAliases: editor-hyperlink-card, plugin-editor-hyperlink-card
surfaces: script-injection, css-vars, color-scheme, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.10.0
sourceCommit: d3b99d4d672a3ee9445e710920d623076b68edf0
documentation: https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/README.md
releaseHistory: https://github.com/halo-sigs/plugin-editor-hyperlink-card/releases
releaseNotes: https://github.com/halo-sigs/plugin-editor-hyperlink-card/releases/tag/v1.10.0
lastChecked: 2026-12-24
contractReference: references/contract.md
historyReference: references/history/1.9.2/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.10.0
knowledgeRevision: 2026-12-24.1
contentReviewedAt: 2026-12-24
reviewScope: static review of fixed manifest, v1.9.2..v1.10.0 diff, Halo >=2.28.0 baseline, custom-icon attribute, encodeURIComponent link-detail query, @layer halo-plugins.editor-hyperlink-card and [data-theme="dark"] selector
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
