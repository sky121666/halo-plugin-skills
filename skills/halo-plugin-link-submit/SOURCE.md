# link-submit Source

upstream: https://github.com/chengzhongxue/link-submit
version: 1.0.7
versionSource: upstream git tag 1.0.7; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: link-submit
haloPluginAliases: link-submit
surfaces: availability-guard, js-api, css-vars, rest-api
sourceKind: github
lifecycle: active
sourceRef: 1.0.7
sourceCommit: 3a630b91323dbe0a4d3cd96802f6705c178df232
documentation: https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
apiDocumentation: https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/api-docs/openapi/v3_0/linkSubmitApi.json
releaseHistory: https://github.com/chengzhongxue/link-submit/tags
releaseNotes: https://github.com/chengzhongxue/link-submit/releases/tag/1.0.7
lastChecked: 2026-12-18
contractReference: references/contract.md
requiresHalo: >=2.22.1
requirementsEvidence: https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.7
knowledgeRevision: 2026-12-18.1
contentReviewedAt: 2026-12-18
reviewScope: pinned manifest, release notes, widget injection, anonymous payload, update validation and group exclusions (source only, no runtime tests)
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
