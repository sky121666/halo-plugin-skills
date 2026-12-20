# Halo 核心版本适配契约来源

product: Halo
edition: community
version: 2.28.0
latestVersion: 2.28.0
sourceKind: github
lifecycle: active
policy: report-only
auditScope: halo-core
requiresHalo: not-applicable
upstream: https://github.com/halo-dev/halo
sourceRef: v2.28.0
sourceCommit: e216b987583f78fc44eab0be174be8cdda9c3dd1
releaseHistory: https://github.com/halo-dev/halo/releases
releaseNotes: https://github.com/halo-dev/halo/releases/tag/v2.28.0
releaseUrl: https://github.com/halo-dev/halo/releases/tag/v2.28.0
officialReleasePage: https://releases.halo.run/
documentation: https://docs.halo.run/guide/install
requirementsEvidence: https://docs.halo.run/guide/prepare
apiChangelog: https://docs.halo.run/developer-guide/plugin/api-changelog
cliUpstream: https://github.com/halo-dev/cli
cliSkills: https://github.com/halo-dev/cli/tree/main/skills
mcpUpstream: https://github.com/halo-dev/plugin-mcp-server
mcpDocumentation: https://github.com/halo-dev/plugin-mcp-server#halo-mcp-server
mcpMinimumHalo: 2.28.0
capabilityOwnership: official-mcp-and-cli-for-runtime-operations
officialToolsGuide: references/official-tools.md
runtimeRequirements: JRE 21 for Halo 2.21 and newer
supportedDeployments: docker-compose,docker,podman,helm,jar,systemd,1panel,bt-panel
contractReference: references/contract.md
lastChecked: 2026-12-20
contentReviewedAt: 2026-12-20
knowledgeRevision: 2026-12-20.1
reviewScope: official release page, installation and upgrade documentation, plugin API changelog, official CLI command surface
historyReference: none
verificationBoundary: static-source-only; no live Halo instance, deployment, backup or rollback was executed
