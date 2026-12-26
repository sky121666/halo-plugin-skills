# lottery Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `lottery` |
| Documentation baseline | `1.1.1` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | `1.1.1` / `dbe66fcfbb6e2b254b12378bd03dedafd440066f`；2026-12-26 核对 `plugin.yaml`、`1.1.0...1.1.1` 安全修复差异与公开／用户中心端点 |
| Skill policy | `report-only` |

## 从 [1.1.0](history/1.1.0/contract.md) 升级

- **最低 Halo 版本保持 `>=2.28.0`**：Halo `<2.28.0` 站点请继续使用 [1.0.2 快照](history/1.0.2/contract.md)。`gradle.properties` 已对齐为 `1.1.1`。
- **公开抽奖详情中奖者 DTO 脱敏（`rest-api`）**：`GET /apis/api.lottery.xhhao.com/v1alpha1/lotteries/{name}` 的 `winners` 改为返回 `PublicWinner`（仅包含 `identifier`、`prizeName`、`winTime`），彻底剥离 `sourceToken` 与 `drawSource`；服务端对 `identifier`（邮箱、手机号／连续 7+ 位数字、用户名）脱敏，碰撞时追加 ` #2`、` #3` 序号。任何自定义前台脚本或客户端不得再假设响应包含原始标识、`sourceToken` 或 `drawSource`。
- **找回接口强制邮箱验证码校验（`rest-api`）**：`POST /apis/api.lottery.xhhao.com/v1alpha1/lotteries/{name}/recover` 的 `RecoverRequest` 新增并强制校验 `verificationCode`；缺失或校验失败时返回 HTTP 200 且 `success: false`、`needVerification: true`，不再支持仅凭邮箱找回参与 `token`。
- **用户中心接口边界加固**：`LotteryUcEndpoint`（`listMyWinnings` / `listMyParticipations`）跳过空邮箱匹配，并将 `page` 下限钳制为 `1`、`size` 限制在 `1..100`。
- **前台卡片与样式零变更**：`LotteryHeadProcessor.java`、`LotteryCard.svelte` 与 `packages/lottery-card/src/lottery-card.css` 在 `1.1.0...1.1.1` 中均无改动，`<lottery-card>` 属性及 `--lottery-bg` / `--lottery-text` 明暗变量保持不变。

## 主题接口

- `LotteryHeadProcessor` 在头部注入带版本参数的 `/plugins/lottery/assets/static/lottery-card.js`（defer）和同目录的 `lottery-card.css`。无抽奖卡片的页面也可能加载资源，主题无需重复引入。
- 保留 `<lottery-card name="…"></lottery-card>`，以及已给出的 `theme`、`api-base`、`content-type`、`content-name`。当类型为 `post` 且提供内容名时优先使用该名作为文章标识，`page` 不推断文章标识。卡片的 `name` 用于选择抽奖活动。
- 组件使用 Svelte 自定义元素，未启用 Shadow DOM。限定主题正文样式的作用域，避免覆盖内部按钮。明暗切换核对 `.dark` 或 `[data-theme="dark"]`，检查 `--lottery-bg` 和 `--lottery-text` 的继承。
- 默认详情读取为 `GET /apis/api.lottery.xhhao.com/v1alpha1/lotteries/{name}`（`winners` 为脱敏后的 `PublicWinner`）。换页后确认新卡片按自己的活动名读数据，旧结果不能替代新活动。

## 验证边界

在无卡片、单卡片、多卡片、无效活动和插件停用时检查正文可读性。冷启动、换页和后退分别核对元素升级、明暗配色与资源数量。核对公开详情 `winners` 仅包含脱敏 `PublicWinner` 字段（无 `sourceToken` / `drawSource`），若存在自定义找回或用户中心调用须核对 `verificationCode` 校验及 `page>=1`、`size<=100` 边界。渲染测试不触发验证码、参与或开奖。

## 固定来源

- [主契约与主题文档](https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/README.md)
- [版本要求与插件清单证据](https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/src/main/resources/plugin.yaml)
- [1.1.1 发行说明](https://github.com/acanyo/plugin-lottery/releases/tag/1.1.1)、[1.1.0...1.1.1 源码对比](https://github.com/acanyo/plugin-lottery/compare/1.1.0...1.1.1)
- [资源注入](https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/src/main/java/com/xhhao/lottery/LotteryHeadProcessor.java)
- [卡片与请求](https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/packages/lottery-card/src/LotteryCard.svelte)
- [样式变量](https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/packages/lottery-card/src/lottery-card.css)
- [公共端点（`LotteryPublicEndpoint.java`）](https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/src/main/java/com/xhhao/lottery/endpoint/LotteryPublicEndpoint.java)、[用户中心端点（`LotteryUcEndpoint.java`）](https://github.com/acanyo/plugin-lottery/blob/dbe66fcfbb6e2b254b12378bd03dedafd440066f/src/main/java/com/xhhao/lottery/endpoint/LotteryUcEndpoint.java)
