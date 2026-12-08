# plugin-douban Source

upstream: https://www.halo.run/store/apps/app-srBOL
version: 1.2.6
versionSource: Halo Store release 1.2.6; public GitHub documentation is pinned separately at v1.2.0
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-douban
haloPluginAliases: plugin-douban
sourceKind: halo-store+github-docs
lifecycle: active
repository: https://github.com/chengzhongxue/plugin-douban
documentationRef: maintainer docs version 1.2.6; public repository v1.2.0 is historical
documentation: https://docs.kunkunyu.com/docs/plugin-douban/finder-api
releaseHistory: https://www.halo.run/store/apps/app-srBOL/releases
lastChecked: 2026-09-22
contractReference: contract.md
latestRequiresHalo: >=2.22.1
requiresHalo: >=2.22.1
requirementsEvidence: https://www.halo.run/store/apps/app-srBOL/releases
pluginIdEvidence: https://docs.kunkunyu.com/docs/plugin-douban
sourceSchemaVersion: 2
latestVersion: 1.2.6
knowledgeRevision: 2026-09-22.1
contentReviewedAt: 2026-09-22
reviewScope: theme-facing contract and cited docs; selected manifest/source checks; no runtime tests
applicability: exact-baseline-only
historicalDocumentationCommit: a23caa804619eee190ef49ca03176468a37e0cd9

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).
