# plugin-bilibili-bangumi Source

upstream: https://github.com/Roozenlz/plugin-bilibili-bangumi
version: 1.4.1
versionSource: upstream git tag 1.4.1; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-bilibili-bangumi
haloPluginAliases: plugin-bilibili-bangumi
surfaces: route, template, finder
sourceKind: github
lifecycle: active
sourceRef: 1.4.1
sourceCommit: 87bcd652b6947b5bfd33035191ae5777e113ed01
documentation: https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
releaseNotes: https://github.com/Roozenlz/plugin-bilibili-bangumi/releases/tag/1.4.1
lastChecked: 2026-12-18
contractReference: contract.md
requiresHalo: >=2.21.0
requirementsEvidence: https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.4.1
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, page parsing, Finder bounds and HTTP 404 paths (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

2026-11-06 来源差异：GitHub 正式 release 为 [1.4.1](https://github.com/Roozenlz/plugin-bilibili-bangumi/releases/tag/1.4.1)，同期 Halo Store 最新版本查询返回 1.4.0。这里的 `latestVersion` 使用已核实的 GitHub 正式发布，不据商店索引较低版本推断 1.4.1 无效或建议降级；实际部署仍核对制品来源。

Historical source snapshot archived on 2026-12-27 when preparing update to 1.5.1. `lastChecked` preserves the prior source-check date.
