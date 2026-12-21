# plugin-douban Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表数据迁移或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-douban` |
| Documentation baseline | `1.2.7` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | tag `1.2.7` / `a147403228d562e667d56abe4b496200990858e1`；2026-11-06 核对发布、manifest、Finder、Router、数据类型和公共 Endpoint |
| Skill policy | `report-only` |

## 版本变化与来源纠正

- 1.2.7 适配 Halo 2.26 并将最低要求升到 2.26。发布说明其余仅称修复 bug，不能扩写成未经核实的具体功能。
- 1.2.6 已发生 SQLite 迁移及 API 数据形状变化，1.2.7 延续扁平 `DoubanMovieData`；旧 Extension 的 `metadata/spec` 包装不适用于当前 Finder 条目。
- 2026-11-06 GitHub tags API 已确认不带 `v` 的 `1.2.1` 至 `1.2.7` 标签。旧记录“公共源码只到 v1.2.0”不再成立。维护者文档站当日证书过期，未绕过 TLS；当前契约改以固定源码为准。
- [1.2.6 历史快照](history/1.2.6/contract.md)保留当时文档证据，不能据其旧来源判断否定后来公开的标签。

## 路由、模板与 Finder

- 路由为 `/douban` 及 `/douban/page/{page}`，模板 `douban.html`；无主题模板时由插件解析默认模板。变量包含 `title`、`douban`、`genres`、`types`、`_templateId`。
- 当前 Router 查询参数是 `type`、`status`（缺省 `done`）、`dataType`、`genre`；页码从路径取得，页大小来自插件 `base.pageSize`。不要把 Finder 的 `page/size` 误写成该路由已支持的查询参数。
- `doubanFinder.list({page, size, type, dataType, status, genre})` 返回分页 `ListResult<DoubanMovieData>`；map 中 `page/size` 应为数字。当前缺省 page=1、size=10；未提供 status 时要求条目有状态。
- `listAllGenres(String type)` 需要类型参数，`listAllType()` 无参数。不要复制旧说明里的零参数 `listAllGenres()`。
- 另有 `list(page,size)`、`list(page,size,type,status)`、`listByType(page,size,type)`、`list(type,status)`、`listByGenre(genre)`、`listByType(type)`、`get(doubanName)`。单参数 `listByType(type)` 固定筛选 `done`，不能与分页重载混为一谈。
- 条目字段为 `id/name/poster/link/doubanId/score/year/type/pubdate/cardSubtitle/dataType/genres`，个人字段为 `favesRemark/favesCreateTime/favesScore/favesStatus`；时间使用 Instant，评分字段为字符串。缺图、缺分及空状态需要回退。

## 公共 API

源码和 OpenAPI 共同确认 `/apis/api.douban.moony.la/v1alpha1/doubanmovies` 的读取端点，以及 `/-/genres`、`/-/types`、`/-/getDoubanDetail`。管理 CRUD 在 `console.api.douban.moony.la` 下，与匿名主题读取分开；旧生成的 Extension 路径不应作为当前 SQLite 数据维护接口依据。无需主题适配不存在的插件能力。

## 验证边界

检查缺失／禁用、默认页／定制页、path 分页与过滤保持、电影／书／音乐等类型、genre 参数、空数据、封面代理、长名称和外链；验证扁平数据形状后才修改主题契约。源码阅读不证明 SQLite 迁移成功、抓取可用或某个主题已兼容。

## 2026-12-18 源码复核

路由默认筛选 `done`，分页链接保留类型、状态、数据类型和流派。直接调用 Map 版 Finder 时，数字字符串不会覆盖页码和页大小的默认值。筛选与翻页需分别验证。

[DoubanRouter.java 77–126](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/DoubanRouter.java#L77-L126)、[DoubanFinderImpl.java 142–175](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/finders/impl/DoubanFinderImpl.java#L142-L175)、[DoubanFinder.java 13–23](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/finders/DoubanFinder.java#L13-L23)。

## 固定来源

- [1.2.7 发布](https://github.com/chengzhongxue/plugin-douban/releases/tag/1.2.7)、[Store 发行](https://www.halo.run/store/apps/app-srBOL/releases/app-release-eajqkmpj)
- [Finder 签名](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/finders/DoubanFinder.java)、[Finder 实现](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/finders/impl/DoubanFinderImpl.java)
- [Router](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/DoubanRouter.java)、[数据类型](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/sqlite/entity/DoubanMovieData.java)
- [公共 Endpoint](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/src/main/java/la/moony/douban/endpoint/DoubanEndpoint.java)、[OpenAPI](https://github.com/chengzhongxue/plugin-douban/blob/a147403228d562e667d56abe4b496200990858e1/api-docs/openapi/v3_0/doubanApi.json)
