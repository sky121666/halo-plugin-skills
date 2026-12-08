# PluginLinks Source

upstream: https://github.com/halo-sigs/plugin-links
version: 2.3.0
versionSource: upstream git tag v2.3.0 + GitHub release notes
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginLinks
haloPluginAliases: PluginLinks
sourceKind: github
lifecycle: active
sourceRef: v2.3.0
sourceCommit: 54abc9582bd3bee41a7e4241afdb21bcc0c7c8c6
documentation: https://github.com/halo-sigs/plugin-links/blob/54abc9582bd3bee41a7e4241afdb21bcc0c7c8c6/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-links/blob/54abc9582bd3bee41a7e4241afdb21bcc0c7c8c6/api-docs/openapi/v3_0/linksV1alpha1Api.json
releaseNotes: https://github.com/halo-sigs/plugin-links/releases/tag/v2.3.0
lastChecked: 2026-09-22
latestRequiresHalo: >=2.25.0
contractReference: contract.md
requiresHalo: >=2.25.0
requirementsEvidence: https://github.com/halo-sigs/plugin-links/blob/54abc9582bd3bee41a7e4241afdb21bcc0c7c8c6/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-links/blob/54abc9582bd3bee41a7e4241afdb21bcc0c7c8c6/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 2.3.0
knowledgeRevision: 2026-09-22.1
contentReviewedAt: 2026-09-22
reviewScope: theme-facing contract and cited docs; selected manifest/source checks; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).
