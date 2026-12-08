# plugin-shiki Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `shiki` |
| Documentation baseline | `1.5.1` |
| Baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-sigs/plugin-shiki` |
| Evidence | Git tag `v1.5.1` at commit `a13a43f`; pinned documentation, plugin manifest and release notes checked on 2026-09-05; target-theme runtime not tested |
| Skill policy | `report-only` |

Canonical runtime plugin ID: `shiki`. `plugin-shiki` is a repository/skill lookup alias.

## Theme Contract

- Primary behavior: code blocks in articles/pages can be highlighted without active theme integration.
- Settings that affect theme compatibility: theme-side rendering toggle, extra render path rules, excluded languages, simple/Mac UI style, light/dark themes.
- Content scope can include articles, pages, moments, Docsme pages, or other paths when configured.
- Language caveat: excluded languages keep the original `pre > code` structure for other JavaScript libraries/plugins.

## Latest Upstream Delta

- Release 1.5.1 removes the Oniguruma WebAssembly runtime from theme-side highlighting and upgrades Shiki to 4.4.3. Recheck code loading, long lines, folding, excluded languages and light/dark mode. The pinned plugin manifest now requires Halo >=2.26.0.

### Earlier release history

- `1.3.2`: upgraded Shiki to 4.2.0.
- `1.4.0`: added notation-based code folding with `[!code fold:start]` / `[!code fold:end]`, moved UI bundle output to Halo 2.25 plugin resource structure, and raised minimum Halo requirement to `>=2.25.0`.
- `1.4.1`: fixed fold-tail control alignment on long code lines.

## Adaptation Decision

- This shared plugin skill records the source baseline only; update target-theme contract versions in the target theme evidence after validation.
- Before raising the theme contract, verify normal code blocks, very long lines, fold markers, dark/light theme switching, excluded languages, and extra render rules on the target theme.

## Validation

- Check normal code blocks, unknown languages, excluded languages, long lines, line highlighting/focus/diff/folding if used, and copy/overflow behavior.
- Check light and dark mode themes.
- Check non-article render paths only when Shiki extra render rules include those paths.
- If raising the theme baseline, inspect upstream release notes, rendering behavior, and target theme code-block CSS before updating the target theme contract evidence.

## Sources

- Plugin usage and theme guide (`v1.5.1`): https://github.com/halo-sigs/plugin-shiki/blob/a13a43f100d04f8739fc0b230cd3f8ef597bb0e1/README.md
- `@halo-dev/shiki-code-element` API: https://github.com/halo-sigs/plugin-shiki/blob/a13a43f100d04f8739fc0b230cd3f8ef597bb0e1/shiki-code-element/README.md#api
- Release `v1.5.1`: https://github.com/halo-sigs/plugin-shiki/releases/tag/v1.5.1
- Shiki transformers: https://shiki.style/packages/transformers
