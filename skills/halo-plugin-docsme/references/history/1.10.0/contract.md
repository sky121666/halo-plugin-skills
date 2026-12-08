# plugin-docsme Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-docsme` |
| Documentation baseline | `1.10.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Source | `https://www.halo.run/store/apps/app-yffxw` |
| Evidence | Halo Store release `1.10.0` and Halo `>=2.26.0` checked on 2026-09-05; target-theme runtime not tested |
| Skill policy | `report-only` |

## Theme Contract

- Feature scope: project documentation, multiple projects, multilingual documents, and multiple versions.
- Built-in templates: the plugin can work without theme support.
- Custom templates: themes can provide `docs.html`, `doc.html`, and `doc-catalog.html`, preferably by composing the plugin's `modules/*` fragments instead of copying their internals.
- Finder API since `1.4.0`: `docsmeProjectsFinder.listAll()` and `docsmeProjectsFinder.list(page, pageSize)`; guard Finder use by plugin availability and minimum version.
- Comments: the provided document fragment uses Halo comments with group `doc.halo.run`, kind `DocTree`, and the current document-tree name.
- Optional integrations: the official `modules/plugin-scripts.html` demonstrates guarded SearchWidget, text-diagram, and KaTeX integration.
- Permissions: Finder results are filtered to projects the current user may access; `authorizeRequired` must not be bypassed by theme code.
- Editor caveat: Halo default editor support may not include every article-bound editor plugin; Markdown import is supported.

## Latest Upstream Delta

- 1.10.0 introduces a free quota: one documentation project per site and one version per project without a license; document reads are not quota-limited. A valid license removes these quotas and enables all six MCP document mutation tools. Do not assume free mode permits those tools or bypass ordinary document authorization.
- Existing projects/versions above the free quota remain maintainable; deletion can release quota but is not an authorized maintenance step merely because this documentation says so.
- The release also fixes document-tree expansion state during batch actions, refresh and navigation. Relevant validation includes quota/license transitions and preserved project/version navigation state.
- Minimum Halo requirement remains >=2.26.0. The current official theme guide is mutable, not a version-pinned source snapshot; no theme runtime test was performed.

For installed 1.9.0, read [its preserved contract](../1.9.0/contract.md). Do not apply the 1.10.0 free-quota model retroactively.

### Previous release changes

- Halo Store 1.8.0 raises the minimum Halo version to 2.26.0 and improves document-tree routing/navigation and encoded permalinks; 1.8.1 fixes ESM editor extensions. Release 1.9.0 adds 11 optional MCP document tools, including write/publish operations. Existing authorization and protected-document rendering remain mandatory; do not infer permission to use those new external write tools.

### Earlier release history

- `1.6.0 -> 1.7.0`: document projects can choose unauthorized handling (`404`, login prompt, or redirect to login), and document versions can be managed.
- `1.7.0` also adapts Halo 2.22+ indexing for performance and stability; no new theme Finder method is listed for this release.
- Theme impact: custom templates must preserve permission-denied behavior and must not render protected project metadata from unfiltered data sources.

## Validation

- Check Docsme pages with built-in templates before adding theme overrides.
- If the theme customizes Docsme templates, check project list, language/version switchers, document detail, comments, and permission-denied states.
- Check all three unauthorized modes and ensure theme layouts do not replace `404` or login behavior with a public document shell.
- Check Halo version compatibility against the store listing before raising the baseline.
- If raising the baseline, use Halo Store and official Docsme docs as primary sources because a public GitHub source was not confirmed.

## Sources

- Halo Store release history: https://www.halo.run/store/apps/app-yffxw/releases
- Official theme adaptation and Finder guide: https://www.halo.run/docs/docsme/develop/theme
- Halo Finder availability/version guard: https://docs.halo.run/developer-guide/theme/finder-apis/plugin#availablepluginname-requiresversion

- Release 1.10.0: https://www.halo.run/store/apps/app-yffxw/releases/app-release-vuhmiwq1
