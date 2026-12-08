# PluginMoments Source

upstream: https://github.com/halo-sigs/plugin-moments
version: 1.18.0
versionSource: upstream git tag v1.18.0; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginMoments
haloPluginAliases: PluginMoments, plugin-moments
sourceKind: github
lifecycle: active
sourceRef: v1.18.0
sourceCommit: 326343c52c330fdbf67ad8aaf36087312f257346
documentation: https://github.com/halo-sigs/plugin-moments/blob/326343c52c330fdbf67ad8aaf36087312f257346/dev/theme-api.md
apiDocumentation: https://github.com/halo-sigs/plugin-moments/blob/326343c52c330fdbf67ad8aaf36087312f257346/api-docs/openapi/v3_0/momentsApi.json
releaseNotes: https://github.com/halo-sigs/plugin-moments/releases/tag/v1.18.0
lastChecked: 2026-09-05
contractReference: contract.md
latestRequiresHalo: >=2.26.0

requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-sigs/plugin-moments/blob/326343c52c330fdbf67ad8aaf36087312f257346/src/main/resources/plugin.yaml

Historical source snapshot. The requirement above was verified against this exact version manifest on 2026-09-22; no runtime test was performed. `lastChecked` preserves the original source-check date.
