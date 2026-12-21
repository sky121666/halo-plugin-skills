# plugin-friends Source

upstream: https://github.com/chengzhongxue/plugin-friends
version: 1.4.6
versionSource: upstream git tag 1.4.6; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-friends
haloPluginAliases: plugin-friends
surfaces: route, template, finder, rest-api, rss-feed
sourceKind: github
lifecycle: active
sourceRef: 1.4.6
sourceCommit: edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea
documentation: https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
apiDocumentation: https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/api-docs/openapi/v3_0/pluginFriendsApi.json
releaseHistory: https://github.com/chengzhongxue/plugin-friends/tags
releaseNotes: https://github.com/chengzhongxue/plugin-friends/releases/tag/1.4.6
lastChecked: 2026-12-18
contractReference: references/contract.md
requiresHalo: >=2.22.0
requirementsEvidence: https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.4.6
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, link filtering, pagination and Finder sort (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
