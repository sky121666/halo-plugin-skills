# editor-hyperlink-card Source

upstream: https://github.com/halo-sigs/plugin-editor-hyperlink-card
version: 1.9.2
versionSource: upstream stable tag v1.9.2; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: editor-hyperlink-card
haloPluginAliases: editor-hyperlink-card, plugin-editor-hyperlink-card
surfaces: script-injection, css-vars, color-scheme, rest-api
sourceKind: github
lifecycle: active
sourceRef: v1.9.2
sourceCommit: dbec29e91fb22863b6baee03db8ae5509eded8e0
documentation: https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/README.md
releaseHistory: https://github.com/halo-sigs/plugin-editor-hyperlink-card/releases
releaseNotes: https://github.com/halo-sigs/plugin-editor-hyperlink-card/releases/tag/v1.9.2
lastChecked: 2026-12-08
contractReference: contract.md
latestRequiresHalo: >=2.22.0
requiresHalo: >=2.22.0
requirementsEvidence: https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.9.2
knowledgeRevision: 2026-12-08.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-25 when updating baseline to 1.10.0. `lastChecked` preserves the prior source-check date.
