# equipment Source

upstream: https://github.com/chengzhongxue/plugin-equipment
version: 1.1.1
versionSource: upstream git tag 1.1.1; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: equipment
haloPluginAliases: plugin-equipment, equipment, PluginEquipment
surfaces: route, template, fragment, finder, rest-api
sourceKind: github
lifecycle: active
sourceRef: 1.1.1
sourceCommit: cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9
documentation: https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/java/com/kunkunyu/equipment/EquipmentRouter.java
pinnedReadme: https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/README.md
releaseHistory: https://github.com/chengzhongxue/plugin-equipment/tags
releaseNotes: https://github.com/chengzhongxue/plugin-equipment/releases/tag/1.1.1
lastChecked: 2026-12-18
contractReference: references/contract.md
requiresHalo: >=2.22.0
requirementsEvidence: https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.1.1
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, public group and equipment queries, filters and paging links (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
