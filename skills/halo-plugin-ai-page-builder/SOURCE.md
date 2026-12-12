# ai-page-builder Source

upstream: https://github.com/halo-dev/plugin-ai-page-builder
version: 1.2.1
versionSource: upstream stable tag v1.2.1; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: ai-page-builder
haloPluginAliases: ai-page-builder, plugin-ai-page-builder
surfaces: route, template, permission
sourceKind: github
lifecycle: active
sourceRef: v1.2.1
sourceCommit: e756fb1d2c6f8dce4a3a6106d4bbb3e3701bef37
documentation: https://github.com/halo-dev/plugin-ai-page-builder/blob/e756fb1d2c6f8dce4a3a6106d4bbb3e3701bef37/README.md
releaseHistory: https://github.com/halo-dev/plugin-ai-page-builder/releases
releaseNotes: https://github.com/halo-dev/plugin-ai-page-builder/releases/tag/v1.2.1
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.26.0
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-dev/plugin-ai-page-builder/blob/e756fb1d2c6f8dce4a3a6106d4bbb3e3701bef37/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-ai-page-builder/blob/e756fb1d2c6f8dce4a3a6106d4bbb3e3701bef37/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.2.1
knowledgeRevision: 2026-12-12.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
