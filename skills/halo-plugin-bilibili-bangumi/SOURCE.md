# plugin-bilibili-bangumi Source

upstream: https://github.com/Roozenlz/plugin-bilibili-bangumi
version: 1.5.1
versionSource: upstream stable release 1.5.1; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-bilibili-bangumi
haloPluginAliases: plugin-bilibili-bangumi
surfaces: route, template, finder
sourceKind: github
lifecycle: active
sourceRef: 1.5.1
sourceCommit: 1fd1fe057ddd6b6e704f715184f7c7ffc021ae95
documentation: https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
releaseNotes: https://github.com/Roozenlz/plugin-bilibili-bangumi/releases/tag/1.5.1
lastChecked: 2026-12-27
contractReference: references/contract.md
historyReference: references/history/1.4.1/contract.md
requiresHalo: >=2.23.0
latestRequiresHalo: >=2.23.0
requirementsEvidence: https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.1
knowledgeRevision: 2026-12-27.1
contentReviewedAt: 2026-12-27
reviewScope: pinned manifest, 1.5.0/1.5.1 release notes, 1.4.1..1.5.1 diff, SQLite local cache, bangumiV2Finder, legacy bangumiFinder compatibility and /bangumis routing (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
