# plugin-friends 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-friends` |
| Documentation baseline | `1.4.6` |
| Baseline Halo requirement | `>=2.22.0` |
| Source | `https://github.com/chengzhongxue/plugin-friends` |
| Evidence | Git tag `1.4.6` / `edb65d5`；固定 README、`FriendFinder.java` 与生成 OpenAPI 核实路由、Finder 与 REST 切面 |
| Skill policy | `report-only` |

## 主题接口

- 路由：`/friends`，对应主题模板 `friends.html`；用于 RSS 友链动态聚合与可选 RSS 展示块。
- 路由变量：`friends`（类型 `UrlContextListResult<FriendPostVo>`）。
- **Finder API (`friendFinder`) 源码纠偏**：`1.4.6` 接口源码确认提供 `listAll()`、`list(page, size)`、`list(Map)`（支持 `page`、`size`、`linkName`、`sort`）、`getByName(name)` 与 `linkGroupBy()`。固定 README 仅列出前两个，以源码接口为准。
- 在线指南记录了 `linkName` 筛选与路径分页，但其示例代码存在引号语法错误，切勿未经校验直接复制。
- 历史数据提示：上游 README 说明 `1.3.4` 发生过数据重构，勿假定早于 `1.3.4` 的数据兼容。

## 验证边界

核查 `/friends` 空态、有数据与分页；检查缺失 Logo／作者链接、外链跳转与长标题；分别验证路由变量与 `friendFinder` 调用。本记录未执行站点实测。

## 固定来源

- [主题与 Finder 指南（`1.4.6`）](https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D)、[`FriendFinder.java`（`1.4.6`）](https://github.com/chengzhongxue/plugin-friends/blob/1.4.6/src/main/java/la/moony/friends/finders/FriendFinder.java)
- [OpenAPI（`1.4.6`）](https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/api-docs/openapi/v3_0/pluginFriendsApi.json)
- [维护者文档（可变）](https://docs.kunkunyu.com/docs/plugin-friends)、[Git Tags](https://github.com/chengzhongxue/plugin-friends/tags)
