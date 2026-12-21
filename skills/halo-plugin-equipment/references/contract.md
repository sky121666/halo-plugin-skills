# plugin-equipment 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `equipment` |
| Documentation baseline | `1.1.1` |
| Baseline Halo requirement | `>=2.22.0` |
| Source | `https://github.com/chengzhongxue/plugin-equipment` |
| Evidence | Git tag `1.1.1` / `cd2043c`；维护者文档、固定 README 与 `EquipmentFinder.java` 核实 `/equipments` 与 `equipments.html` |
| Skill policy | `report-only` |

规范运行时插件 ID 为 `equipment`；仓库与技能名 `plugin-equipment` 仅作检索别名。

## 主题接口

- 路由：`/equipments` 与 `/equipments/page/{page}`（可选 `group` 参数）；插件自带默认模板，主题可提供 `equipments.html` 覆盖。
- 内置可复用片段命名空间：`plugin:equipment:modules/*`。
- 模板上下文变量：`groups`（`EquipmentGroupVo` 列表）与 `equipments`（分页 `EquipmentVo` 结果）。
- `equipmentFinder` 经 `1.1.1` 接口源码确认支持：`groupBy()`、`listAll()`、`listBy(group)`、`list(page, size)`、`list(page, size, group)`。
- **字段纠偏**：`spec.cover` 为封面图、`spec.url` 为装备链接；部分上游示例将两者写混，须以模型与源码为准。
- 注解目标分组为 `equipment.kunkunyu.com`，类型 `Equipment` 与 `EquipmentGroup`。

## 验证边界

新增自定义模板前先核对 `/equipments` 默认行为；检查空列表、分组与分页渲染、缺失封面、长名称与外链跳转。本记录未执行站点实测。

## 2026-12-18 源码复核

公开只读接口使用 `/apis/api.equipment.kunkunyu.com/v1alpha1`。以 GET 请求 `/equipmentgroups` 和 `/equipments`。装备列表的 `keyword` 匹配展示名，`group` 精确匹配分组名。模板分页保留 `group`。

[EquipmentGroupQueryEndpoint.java 29–46](https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/java/com/kunkunyu/equipment/EquipmentGroupQueryEndpoint.java#L29-L46)、[EquipmentQueryEndpoint.java 29–54](https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/java/com/kunkunyu/equipment/EquipmentQueryEndpoint.java#L29-L54)、[EquipmentPublicQuery.java 30–56](https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/java/com/kunkunyu/equipment/EquipmentPublicQuery.java#L30-L56)、[EquipmentRouter.java 73–93](https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/java/com/kunkunyu/equipment/EquipmentRouter.java#L73-L93)。

## 固定来源

- [固定 README（`1.1.1`）](https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/README.md)、[`EquipmentFinder.java`（`1.1.1`）](https://github.com/chengzhongxue/plugin-equipment/blob/cd2043cc3c7d299ca78e3021ee78a87a00d1fdd9/src/main/java/com/kunkunyu/equipment/finders/EquipmentFinder.java)
- [发行说明（1.1.1）](https://github.com/chengzhongxue/plugin-equipment/releases/tag/1.1.1)、[Git Tags](https://github.com/chengzhongxue/plugin-equipment/tags)
