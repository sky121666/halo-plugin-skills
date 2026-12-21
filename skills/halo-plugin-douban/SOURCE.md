# plugin-douban Source
upstream: https://github.com/chengzhongxue/plugin-douban
version: 1.2.7
versionSource: upstream stable release 1.2.7; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-douban
haloPluginAliases: plugin-douban
surfaces: route, template, finder, rest-api
sourceKind: github
lifecycle: active
repository: https://github.com/chengzhongxue/plugin-douban
documentationRef: git tag 1.2.7 at fixed source commit
documentation: https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/finders/DoubanFinder.java
releaseHistory: https://github.com/chengzhongxue/plugin-douban/releases
lastChecked: 2026-12-18
contractReference: references/contract.md
latestRequiresHalo: >=2.26.0
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.2.7
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, path paging, query defaults and typed Finder inputs (source only, no runtime tests)
applicability: exact-baseline-only
historicalDocumentationCommit: a23caa804619eee190ef49ca03176468a37e0cd9
historyReference: references/history/1.2.6/contract.md
sourceRef: 1.2.7
sourceCommit: a147403228d562e667d56abe4b496200990858e1
releaseNotes: https://github.com/chengzhongxue/plugin-douban/releases/tag/1.2.7
apiDocumentation: https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/api-docs/openapi/v3_0/doubanApi.json

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
