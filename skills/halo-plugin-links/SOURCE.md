# PluginLinks Source
upstream: https://github.com/halo-sigs/plugin-links
version: 2.5.0
versionSource: upstream stable release v2.5.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginLinks
haloPluginAliases: PluginLinks
surfaces: route, template, finder, rss-finder, rest-api, application-form
sourceKind: github
lifecycle: active
sourceRef: v2.5.0
sourceCommit: 489c0528f7b4d4ec6fb9f71f72581348f073804d
documentation: https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/api-docs/openapi/v3_0/linksV1alpha1Api.json
releaseNotes: https://github.com/halo-sigs/plugin-links/releases/tag/v2.5.0
lastChecked: 2026-12-08
latestRequiresHalo: >=2.26.0
contractReference: references/contract.md
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.5.0
knowledgeRevision: 2026-11-06.1
contentReviewedAt: 2026-11-06
reviewScope: fixed manifest, release changes and affected theme/API source; no runtime or credential tests
applicability: exact-baseline-only
historyReference: references/history/2.3.0/contract.md

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
