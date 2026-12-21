# lottery Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `lottery` |
| Documentation baseline | `1.1.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | `1.1.0` / `1ee85d8430b7631189f333f2e367e59effae422d`；2026-12-21 核对 `plugin.yaml`、`1.0.2...1.1.0` 源码差异与主题侧接口 |
| Skill policy | `report-only` |

## 从 [1.0.2](history/1.0.2/contract.md) 升级

- **最低 Halo 版本提升至 `>=2.28.0`**：Halo `<2.28.0` 站点请继续使用 [1.0.2 快照](history/1.0.2/contract.md)。`gradle.properties` 已与标签对齐为 `1.1.0`。
- **前台主题接口零变更**：`LotteryHeadProcessor.java`、`LotteryCard.svelte`、`packages/lottery-card/src/lottery-card.css` 与 `LotteryPublicEndpoint.java` 在 `1.0.2...1.1.0` 中均无改动，`<lottery-card>` 属性、`--lottery-bg` / `--lottery-text` 明暗变量及公开读取端点保持不变。
- **管理端与编辑器适配 Halo 2.28**：UI 迁移至 `@halo-dev/*@2.28.0` ESM 输出（`resources/main/ui`）、`@layer halo-plugins.*` 样式隔离与 Jackson 3（`tools.jackson.*`）；编辑器构建通过 `lottery:scope-card-css` 将预览用 `lottery-card.css` 的 `:root` / `.dark` 收敛至 `.lottery-card-editor-wrapper` 并为 `@keyframes` 加前缀，不影响前台静态资源。

## 主题接口

- `LotteryHeadProcessor` 在头部注入带版本参数的 `/plugins/lottery/assets/static/lottery-card.js`（defer）和同目录的 `lottery-card.css`。无抽奖卡片的页面也可能加载资源，主题无需重复引入。
- 保留 `<lottery-card name="…"></lottery-card>`，以及已给出的 `theme`、`api-base`、`content-type`、`content-name`。当类型为 `post` 且提供内容名时优先使用该名作为文章标识，`page` 不推断文章标识。卡片的 `name` 用于选择抽奖活动。
- 组件使用 Svelte 自定义元素，未启用 Shadow DOM。限定主题正文样式的作用域，避免覆盖内部按钮。明暗切换核对 `.dark` 或 `[data-theme="dark"]`，检查 `--lottery-bg` 和 `--lottery-text` 的继承。
- 默认详情读取为 `GET /apis/api.lottery.xhhao.com/v1alpha1/lotteries/{name}`。换页后确认新卡片按自己的活动名读数据，旧结果不能替代新活动。

## 验证边界

在无卡片、单卡片、多卡片、无效活动和插件停用时检查正文可读性。冷启动、换页和后退分别核对元素升级、明暗配色与资源数量。渲染测试不触发验证码、参与或开奖。

## 固定来源

- [主契约与主题文档](https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/README.md)
- [版本要求与插件清单证据](https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/src/main/resources/plugin.yaml)
- [1.1.0 发行说明](https://github.com/acanyo/plugin-lottery/releases/tag/1.1.0)、[1.0.2...1.1.0 源码对比](https://github.com/acanyo/plugin-lottery/compare/1.0.2...1.1.0)
- [资源注入](https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/src/main/java/com/xhhao/lottery/LotteryHeadProcessor.java)
- [卡片与请求](https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/packages/lottery-card/src/LotteryCard.svelte)
- [样式变量](https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/packages/lottery-card/src/lottery-card.css)
- [公共端点](https://github.com/acanyo/plugin-lottery/blob/1ee85d8430b7631189f333f2e367e59effae422d/src/main/java/com/xhhao/lottery/endpoint/LotteryPublicEndpoint.java)
