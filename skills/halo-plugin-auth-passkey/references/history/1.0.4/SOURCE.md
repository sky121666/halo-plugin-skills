# auth-passkey Source

upstream: https://github.com/iLay1678/halo-plugin-auth-passkey
version: 1.0.4
versionSource: upstream git tag v1.0.4; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: auth-passkey
haloPluginAliases: auth-passkey, halo-plugin-auth-passkey
sourceKind: github
lifecycle: active
sourceRef: v1.0.4
sourceCommit: 7d7585b70d51080e660f13f0cca5e87ea7a1291e
documentation: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7d7585b70d51080e660f13f0cca5e87ea7a1291e/README.md#api-%E6%96%87%E6%A1%A3
releaseHistory: https://github.com/iLay1678/halo-plugin-auth-passkey/releases
lastChecked: 2026-09-22
contractReference: contract.md
requiresHalo: >=2.22.5
requirementsEvidence: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7d7585b70d51080e660f13f0cca5e87ea7a1291e/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7d7585b70d51080e660f13f0cca5e87ea7a1291e/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.0.4
knowledgeRevision: 2026-09-22.1
contentReviewedAt: 2026-09-22
reviewScope: theme-facing contract and cited docs; selected manifest/source checks; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).
