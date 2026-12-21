# online Source

upstream: https://github.com/Zyx-2012/plugin-online
version: 1.0.5
versionSource: upstream git tag 1.0.5; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: online
haloPluginAliases: plugin-online, online
surfaces: script-injection, websocket, rest-api, reading-progress
sourceKind: github
lifecycle: active
sourceRef: 1.0.5
sourceCommit: b8e9a1721716b7154280eb50199305e5c8207f74
documentation: https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/README.md#api
releaseHistory: https://github.com/Zyx-2012/plugin-online/tags
releaseNotes: https://github.com/AitfenRillwain/plugin-online/releases/tag/1.0.5
lastChecked: 2026-12-18
contractReference: references/contract.md
requiresHalo: >=2.23.0
requirementsEvidence: https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.5
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, WebSocket identity, reading progress broadcast and event payload (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
