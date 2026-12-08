# plugin-equipment Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `equipment` |
| Documentation baseline | `1.1.1` |
| Source | `https://github.com/chengzhongxue/plugin-equipment` |
| Evidence | Git tag `1.1.1` at commit `cd2043c`; maintainer docs and pinned README document `/equipments` and `equipments.html` |
| Skill policy | `report-only` |

## Theme Contract

- Route: `/equipments`.
- Template: `equipments.html`.
- Built-in template: plugin can work without theme support.
- Custom template: themes may provide `equipments.html`.
- Management scope: Console equipment management.
- Canonical manifest ID is `equipment`; the repository/skill name `plugin-equipment` is a lookup alias. Built-in fragments use `plugin:equipment:modules/*`.
- `equipmentFinder` supports `groupBy()`, `listAll()`, `listBy(group)`, `list(page,size)`, `list(page,size,group)`; confirmed by the 1.1.1 interface and maintainer theme guide.
- Routes include `/equipments/page/{page}` and optional `group`. Template variables include `groups` (`EquipmentGroupVo` list) and `equipments` (paged `EquipmentVo` results).
- `spec.cover` is the image; `spec.url` is the equipment link. Some upstream examples mix them: follow the documented model/source, not the inconsistent example.
- Annotation targets use group `equipment.kunkunyu.com`, kinds `Equipment` and `EquipmentGroup`.

## Validation

- Check `/equipments` with built-in behavior before adding custom templates.
- If custom template exists, check empty list, populated list, missing images, long names, and external links.
- Verify grouped/paged rendering, missing covers and the selected Finder overload.
- If raising the baseline, inspect upstream docs and release notes before updating `SOURCE.md`.

## Sources

- Maintainer documentation: https://docs.kunkunyu.com/docs/equipment/theme
- Pinned README (`1.1.1`): https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/README.md
- Tags: https://github.com/chengzhongxue/plugin-equipment/tags

- Finder interface (1.1.1): https://github.com/chengzhongxue/plugin-equipment/blob/1.1.1/src/main/java/com/kunkunyu/equipment/finders/EquipmentFinder.java
