# plugin-online Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `online` |
| Documentation baseline | `1.0.5` |
| Source | `https://github.com/Zyx-2012/plugin-online` |
| Evidence | Git tag `1.0.5` at commit `b8e9a17`; pinned README documents injected frontend script, WebSocket behavior, REST APIs, events, and theme examples |
| Skill policy | `report-only` |

Canonical runtime plugin ID: `online`. `plugin-online` is a repository/skill lookup alias.

## Theme Contract

- Primary behavior: plugin injects frontend script through `TemplateFooterProcessor`.
- Realtime behavior: frontend opens a WebSocket and reports current page path.
- Reading progress: frontend reports scroll progress and can show other anonymous readers on the same page.
- REST base path: `/apis/online-user.zyx2012.cn/v1alpha1`.
- Public endpoints: `/stats`, `/stats/summary`, and `/stats/reading-progress?uri=...`.
- Theme optional UI: total online count can be rendered by fetching `/stats/summary`.
- Privacy caveat: anonymous IDs should not be treated as real user identity.

## Validation

- Check pages with and without the injected script, WebSocket unavailable states, and API failure fallback.
- Check online count UI only if the theme explicitly renders it.
- Check reading-progress dots against fixed headers, sidebars, and mobile safe areas.
- Do not expose IPs, real user identity, or raw session identifiers in theme output.
- If raising the baseline, inspect upstream release notes and API behavior before updating `SOURCE.md`.

## Sources

- API and theme examples (`1.0.5`): https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/README.md#api
- Tags: https://github.com/Zyx-2012/plugin-online/tags
