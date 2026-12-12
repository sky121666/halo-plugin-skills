# PluginFeed Source

upstream: https://github.com/halo-dev/plugin-feed
version: 1.5.0
versionSource: upstream stable tag v1.5.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginFeed
haloPluginAliases: PluginFeed, plugin-feed, feed
surfaces: route, rss-feed, rest-api, plugin-sdk
sourceKind: github
lifecycle: active
sourceRef: v1.5.0
sourceCommit: 24131f1bc7d1c6bffcdf2a192127af886d0ac0bb
documentation: https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/README.md
releaseHistory: https://github.com/halo-dev/plugin-feed/releases
releaseNotes: https://github.com/halo-dev/plugin-feed/releases/tag/v1.5.0
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.21.0
requiresHalo: >=2.21.0
requirementsEvidence: https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.0
knowledgeRevision: 2026-12-12.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
