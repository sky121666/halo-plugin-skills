# vote Source

upstream: https://github.com/chengzhongxue/plugin-vote
version: 1.1.3
versionSource: upstream stable tag 1.1.3; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: vote
haloPluginAliases: vote, plugin-vote
surfaces: script-injection, css-vars, color-scheme, rest-api
sourceKind: github
lifecycle: active
sourceRef: 1.1.3
sourceCommit: dd652d2f6eba2948a85572e51e8e70ddad81d873
documentation: https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/README.md
releaseHistory: https://github.com/chengzhongxue/plugin-vote/releases
releaseNotes: https://github.com/chengzhongxue/plugin-vote/releases/tag/1.1.3
lastChecked: 2026-12-13
contractReference: references/contract.md
latestRequiresHalo: >=2.22.0
requiresHalo: >=2.22.0
requirementsEvidence: https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/app/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/app/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.1.3
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
