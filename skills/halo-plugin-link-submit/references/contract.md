# link-submit Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `link-submit` |
| Documentation baseline | `1.0.7` |
| Source | `https://github.com/chengzhongxue/link-submit` |
| Evidence | Git tag `1.0.7` at commit `3a630b9`; pinned theme guide documents `LinkSubmitWidget.open()` and CSS variables, with generated OpenAPI for backend contracts |
| Skill policy | `report-only` |

## Theme Contract

- Availability guard: `pluginFinder.available('link-submit')`.
- Trigger API: `LinkSubmitWidget.open()`.
- Feature scope: self-service friend-link submission and modification.
- Styling: theme can set CSS variables such as `--link-submit-widget-base-font-size`, `--link-submit-widget-base-font-family`, `--link-submit-widget-base-rounded`, background, modal layer, form, border, label, and placeholder colors.
- Relationship: usually paired with a friend-link page; do not assume PluginLinks and link-submit share the same lifecycle unless the project confirms it.

## Optional direct API integration

The maintainer theme guide also documents `POST /apis/anonymous.link.submit.kunkunyu.com/v1alpha1/linksubmits/-/submit` and `GET /apis/anonymous.link.submit.kunkunyu.com/v1alpha1/linkgroups`. Submission fields include `type` (`add`/`update`), `displayName`, `url`, `logo`, `email`, `description`, `updateDescription`, `groupName`, `rssUrl`. Confirm current validation and permissions before implementing a custom form. Do not silently replace a working widget integration or submit real data during a source audit.

## Validation

- Check that no submit entry renders when the plugin is unavailable.
- Check modal open/close, required fields, submission errors, success state, duplicate submission, and mobile layout.
- Check CSS variable overrides in light and dark modes.
- If raising the baseline, inspect upstream docs and release notes before updating `SOURCE.md`.

## Sources

- Theme integration guide (`1.0.7`): https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
- OpenAPI (`1.0.7`): https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/api-docs/openapi/v3_0/linkSubmitApi.json
- Maintainer documentation: https://docs.kunkunyu.com/docs/link-submit
- Tags: https://github.com/chengzhongxue/link-submit/tags

- Direct API and widget guide: https://docs.kunkunyu.com/docs/link-submit/theme
