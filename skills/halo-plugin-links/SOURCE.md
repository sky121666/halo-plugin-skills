# PluginLinks Source
upstream: https://github.com/halo-sigs/plugin-links
version: 2.6.0
versionSource: upstream stable release v2.6.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginLinks
haloPluginAliases: PluginLinks
surfaces: route, template, finder, rss-finder, rest-api, application-form
sourceKind: github
lifecycle: active
sourceRef: v2.6.0
sourceCommit: 047c226b926cba032a83e05103e72faaa3e3ea6d
documentation: https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/api-docs/openapi/v3_0/linksV1alpha1Api.json
releaseNotes: https://github.com/halo-sigs/plugin-links/releases/tag/v2.6.0
lastChecked: 2026-12-20
latestRequiresHalo: >=2.28.0
contractReference: references/contract.md
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.6.0
knowledgeRevision: 2026-12-20.1
contentReviewedAt: 2026-12-20
reviewScope: fixed manifest, v2.5.0..v2.6.0 diff, Halo 2.28 baseline, SQLite lifecycle simplification and affected theme/API source; no runtime or credential tests
applicability: exact-baseline-only
historyReference: references/history/2.5.0/contract.md

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
