# lottery Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `lottery` |
| Documentation baseline | `1.0.2` |
| Baseline Halo requirement | `>=2.22.0` |
| Evidence | `1.0.2` / `c4e5d29fc7fc82b8de48df1a54c9f74033165d91`；2026-12-13 核对 manifest、文档与主题侧接口 |
| Skill policy | `report-only` |

发行标签为 `1.0.2`，发行说明正文提到 `1.0.2-rc1`，[固定提交的构建配置](https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/gradle.properties)仍写着 `1.0.1-rc1`。已按 GitHub 公开的 SHA-256 核对发行附件 `plugin-lottery-1.0.2.jar`，包内 `plugin.yaml` 确认插件 ID 为 `lottery`、版本为 `1.0.2`、Halo 要求为 `>=2.22.0`。下列接口按标签对应的源码核对。

## 主题接口

- `LotteryHeadProcessor` 在头部注入带版本参数的 `/plugins/lottery/assets/static/lottery-card.js`（defer）和同目录的 `lottery-card.css`。无抽奖卡片的页面也可能加载资源，主题无需重复引入。
- 保留 `<lottery-card name="…"></lottery-card>`，以及已给出的 `theme`、`api-base`、`content-type`、`content-name`。当类型为 `post` 且提供内容名时优先使用该名作为文章标识，`page` 不推断文章标识。卡片的 `name` 用于选择抽奖活动。
- 组件使用 Svelte 自定义元素，未启用 Shadow DOM。限定主题正文样式的作用域，避免覆盖内部按钮。明暗切换核对 `.dark` 或 `[data-theme="dark"]`，检查 `--lottery-bg` 和 `--lottery-text` 的继承。
- 默认详情读取为 `GET /apis/api.lottery.xhhao.com/v1alpha1/lotteries/{name}`。换页后确认新卡片按自己的活动名读数据，旧结果不能替代新活动。

## 验证边界

在无卡片、单卡片、多卡片、无效活动和插件停用时检查正文可读性。冷启动、换页和后退分别核对元素升级、明暗配色与资源数量。渲染测试不触发验证码、参与或开奖。

## 固定来源

- [主契约与主题文档](https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/README.md)
- [版本要求与插件清单证据](https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/src/main/resources/plugin.yaml)
- [1.0.2 发行说明](https://github.com/acanyo/plugin-lottery/releases/tag/1.0.2)
- [资源注入](https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/src/main/java/com/xhhao/lottery/LotteryHeadProcessor.java)
- [卡片与请求](https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/packages/lottery-card/src/LotteryCard.svelte)
- [样式变量](https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/packages/lottery-card/src/lottery-card.css)
- [公共端点](https://github.com/acanyo/plugin-lottery/blob/c4e5d29fc7fc82b8de48df1a54c9f74033165d91/src/main/java/com/xhhao/lottery/endpoint/LotteryPublicEndpoint.java)
