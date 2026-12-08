# mcp-server Source

upstream: https://github.com/halo-dev/plugin-mcp-server
version: 1.4.1
versionSource: upstream stable tag v1.4.1; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: mcp-server
haloPluginAliases: mcp-server, plugin-mcp-server
surfaces: route
sourceKind: github
lifecycle: active
sourceRef: v1.4.1
sourceCommit: 963a5f2f36dde542be1190b66c82c29aa16ac364
documentation: https://github.com/halo-dev/plugin-mcp-server/blob/963a5f2f36dde542be1190b66c82c29aa16ac364/dev/dev.md
releaseHistory: https://github.com/halo-dev/plugin-mcp-server/releases
releaseNotes: https://github.com/halo-dev/plugin-mcp-server/releases/tag/v1.4.1
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.26.0
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-dev/plugin-mcp-server/blob/963a5f2f36dde542be1190b66c82c29aa16ac364/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-mcp-server/blob/963a5f2f36dde542be1190b66c82c29aa16ac364/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.4.1
knowledgeRevision: 2026-12-08.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
