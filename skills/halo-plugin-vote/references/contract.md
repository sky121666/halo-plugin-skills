# vote Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `vote` |
| Documentation baseline | `1.1.3` |
| Baseline Halo requirement | `>=2.22.0` |
| Evidence | `1.1.3` / `dd652d2f6eba2948a85572e51e8e70ddad81d873`；2026-12-13 核对 manifest、文档与主题侧接口 |
| Skill policy | `report-only` |

## 主题接口

- 1.1.3 适配 Halo 2.22.0。`VoteHeadProcessor` 在头部注入带版本参数的 `/plugins/vote/assets/static/vote.iife.js`（defer）和同目录的 `var.css`。换页复用已有脚本，不要重复注册元素。
- 保留 `<vote-block id="…"></vote-block>`。Lit 组件将 `id` 映射为 `name`，连接时标识非空才读取 `GET /apis/api.vote.kunkunyu.com/v1alpha1/votes/{name}/detail`。主动提交另走 `POST /apis/api.vote.kunkunyu.com/v1alpha1/votes/{name}/submit`。
- 全局宿主与离页清理：用户弹窗 `vote-user-modal` 与提示容器 `body > vote-toast-container` 均挂载在 `document.body` 直接子节点下。`vote-user-modal` 首次创建时设置投票名和选项，复用已有弹窗时只重新打开，依次打开两个不同投票的弹窗需检查选项和用户列表是否属于当前投票。在 Swup／PJAX 局部换页离页时，主题应对 `body > vote-user-modal` 与 `body > vote-toast-container` 执行 `.close?.()` / `.remove()` 清理，避免旧页弹窗或 Toast 提示残留在新页面中。
- 检查 `--vote-text-title-color` 等变量在 `.dark`、`.color-scheme-dark` 和 `.color-scheme-auto` 下的值。样式表中针对 `friends-rss` 的选择器不能证明 `vote-block` 接受同样的配色属性。

## 验证边界

分别核对有效和空标识、详情不可用、无投票页面、重复进入、Swup／PJAX 离页后 `body > vote-user-modal` 与 `body > vote-toast-container` 是否已清理，以及浏览器后退。切换浅色、深色和跟随系统，核对可读性和弹窗数量。只读回归不提交投票。

## 固定来源

- [主契约与主题文档](https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/README.md)
- [版本要求与插件清单证据](https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/app/src/main/resources/plugin.yaml)
- [1.1.3 发行说明](https://github.com/chengzhongxue/plugin-vote/releases/tag/1.1.3)
- [资源注入](https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/app/src/main/java/com/kunkunyu/vote/VoteHeadProcessor.java)
- [元素与请求](https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/packages/vote/src/vote-block.ts)
- [用户弹窗](https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/packages/vote/src/vote-user-modal.ts)
- [配色变量](https://github.com/chengzhongxue/plugin-vote/blob/dd652d2f6eba2948a85572e51e8e70ddad81d873/packages/vote/var.css)
