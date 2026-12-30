# PluginContactForm Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方发行说明、商店元数据、当前文档及沿用自 `2.1.3` 的发行制品／运行态观测整理（无公开固定源码，`2.2.0` 未重新实测）。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginContactForm` |
| Documentation baseline | `2.2.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | 2026-12-29 核对 `2.2.0` 发行说明（`app-release-7nalqi0f`）、商店附件元数据（`PluginContactForm` `2.2.0`，`requires >=2.28.0`；免费与授权功能另需应用市场插件 `>=1.19.0`）及表单设计、投放和 API 指南；10 个自定义元素宿主、双代 CSS 变量、脚本与全局变量沿用 `2.1.3` 发行制品／运行态观测，`2.2.0` 待人工复核 |
| Skill policy | `report-only` |

## 从 [2.1.3](history/2.1.3/contract.md) 升级（含闭源人工复核项）

- **最低 Halo 要求提升至 `>=2.28.0`**：商店发行版 `2.2.0` 将 `requires` 从 `>=2.26.0` 提高至 `>=2.28.0`（免费与授权功能另需应用市场插件 `>=1.19.0`）；Halo 2.26 / 2.27 站点请保留 [2.1.3](history/2.1.3/contract.md)。
- **Halo 2.28 适配与前台语义主题色**：控制台迁移至 Halo 2.28 组件与设计令牌、插件样式隔离并跟随宿主明暗主题方案；重设计「投放与分享」与「数据分析」工作区；**前台自动投放弹窗、内联触发按钮与公开表单组件改用 Halo 语义主题色，适配浅色与深色主题**；修复自动化工作区底部遮挡、窄屏收件箱筛选器裁切以及按钮字号与对齐异常。
- **需人工复核的前台接口细节（闭源发行无 `compareUrl` 与 `sourceCommit`）**：
  1. 复核前台自动投放弹窗、内联触发按钮与公开表单改用 Halo 语义主题色后，在明暗模式切换下与主题覆写的双代 CSS 变量（`--cf-*` / `--halo-contact-form-*`）、`color-scheme` 及 `--halo-contact-form-stack-offset` 的优先级与对比度；
  2. 复核全部 10 个 `halo-contact-form*` 自定义元素宿主在局部导航／PJAX 离页时的清理表现；
  3. 复核注入脚本（`/plugins/PluginContactForm/assets/static/contact-form-display.iife.js`、`/contact-form/embed.js`）、全局变量（`var autoContactFrom`、`window.contactFormTracking`）与 `/apis/api.forms.halo.run/v1alpha1/forms/...` 提交契约无回归。

## 从 [2.1.2](history/2.1.2/contract.md) 升级

`2.1.3` 修复了单选选中时仍提示未选中的问题（延续 [2.1.2](history/2.1.2/contract.md) 对复选框组和选项字段数量校验的修复）。因属 Halo 应用市场闭源发行（无 `compareUrl` 与 `sourceCommit`），发行说明未披露修复覆盖哪些单选控件形态以及是否涉及服务端提交校验，需人工复核：

- 在**嵌入表单**中，分别检查必填／可选单选字段的未选、选中、切换选项及错误提示消除。
- 在**自定义页面** API 集成中，按当前已发布表单生成的字段契约核对单选标量值与多选数组值格式，并核对 `FORM_INVALID_SUBMISSION` 与 `FORM_STALE_REVISION` 处理。

## 从 [2.1.1](history/2.1.1/contract.md) 升级

`2.1.2` 修复了复选框组在满足提交条件时仍提示未选择的问题，也修正了选项字段的数量校验。收件箱新增了复制提交者 ID 的操作，发行说明未提及公开提交回执新增字段。

- 在**嵌入表单**中，按已发布字段的必填设置和数量限制分别检查未选、恰好达到下限、恰好达到上限及越界的情况。合规选择应通过该字段校验，越界时应提示修正，改回有效数量后提示应解除。
- 在**自定义页面**中，按已发布字段契约构造 `values`。多选答案若声明为数组，即使只选一项也保留数组。遇到 `FORM_INVALID_SUBMISSION` 时保留输入并展示字段错误，遇到 `FORM_STALE_REVISION` 时重新读取表单并请访客核对答案。

## 主题接口

- **脚本注入与全局对象 (`script-injection`)**：
  - 沿用 `2.1.3` 发行制品与运行态观测到的脚本路径为 `/plugins/PluginContactForm/assets/static/contact-form-display.iife.js` 与 `/contact-form/embed.js`（用于排查与去重校验，加载由插件负责；`2.2.0` 未重新抓包／实测，升级时须人工复核）。
  - 页面注入的全局变量真实拼写为 `var autoContactFrom`（注意是 `From` 而非 `Form`，主题兼容或检测代码切勿按直觉误拼），前端跟踪对象为 `window.contactFormTracking`（均沿用 `2.1.3` 观测，`2.2.0` 待人工复核）。
  - 嵌入时每个页面只保留一份完整加载脚本。仅复制表单元素、手动弹窗或悬浮按钮时，先确认页面已加载对应脚本。站内使用相对地址，换页时复用加载器。
- **自定义元素宿主与离页清理 (`script-injection` / `application-form`)**：
  - 以下 10 个自定义元素宿主沿用 `2.1.3` 观测（`2.2.0` 待人工复核）：`halo-contact-form`、`halo-contact-form-single`、`halo-contact-form-auto-loader`、`halo-contact-form-auto-display`、`halo-contact-form-floating`、`halo-contact-form-popup`、`halo-contact-form-trigger`、`halo-contact-form-legacy`、`halo-contact-form-toast`、`halo-contact-form-toast-container`。
  - 使用局部导航 / PJAX 切页离页时，主动清理动态挂载的悬浮、弹窗、自动展示与提示宿主（含 `halo-contact-form-auto-loader`、`halo-contact-form-auto-display`、`halo-contact-form-floating`、`halo-contact-form-popup`、`halo-contact-form-toast`、`halo-contact-form-toast-container` 等），避免旧页弹窗、浮标或提示残留到新页面。
- **双代 CSS 变量与明暗主题 (`css-vars`)**：
  - 沿用 `2.1.3` 观测，插件同时使用双代 CSS 变量前缀：`--cf-*` 与 `--halo-contact-form-*`（`2.2.0` 改用 Halo 语义主题色后待人工复核覆写优先级与明暗对比度）。主题定制配色、圆角、阴影或暗色模式时，需同时覆写两代变量并在相关宿主上同步声明 `color-scheme`（`light` / `dark`），防止 Shadow DOM 内原生输入控件与滚动条出现明暗割裂。
  - 悬浮入口与主题右下角工具栏或返回顶部按钮共存时，通过 `--halo-contact-form-stack-offset` 调整垂直堆叠偏移量，避免互相遮挡。
- **自动展示与 REST API (`application-form` / `rest-api`)**：
  - 自动展示按路径和展示方式判断。分别检查精确路径 `/contact` 和包含子路径的 `/products/**`。同一位置、同一展示方式有多个候选时，优先级数值较小的排在前面。
  - 表单的稳定标识 `name` 与链接路径 `slug` 用途不同。读取已发布表单用 `GET /apis/api.forms.halo.run/v1alpha1/forms/{name}/by-name` 或 `GET /apis/api.forms.halo.run/v1alpha1/forms/{slug}`。字段变更重新发布后，重新获取接入示例。
  - 自定义页面按稳定标识读取后，使用返回的最新 `slug` 和当前 `revisionHash` 提交到 `POST /apis/api.forms.halo.run/v1alpha1/forms/{slug}/submissions`。同一次提交因网络异常重试时复用原请求和 `Idempotency-Key`，修改答案后再创建新的提交尝试。
  - 跟踪和自动展示配置的缓存机制见 [2.1.1 发行说明](https://www.halo.run/store/apps/app-gSebd/releases/app-release-tubjbpho)。主题不要长期保存首次响应中的显示配置。

## 验证边界

发行说明未列出公开路由或请求结构变更，也未说明哪些控件共用数量校验、校验发生在何处或具体错误响应。升级时对照当前表单生成的字段契约与示例，分别人工复核组件提示和服务端返回。不要将单个控件的表现套用到所有选择字段。

从匹配路径切至不匹配路径再返回，核对脚本数量（`/plugins/PluginContactForm/assets/static/contact-form-display.iife.js` 与 `/contact-form/embed.js`）、`autoContactFrom` / `window.contactFormTracking` 状态、展示位置以及 10 个自定义元素宿主的离页清理。在明暗模式切换下复核 `--cf-*`、`--halo-contact-form-*`、`color-scheme` 与 `--halo-contact-form-stack-offset` 表现。用未发布、下线或删除的表单验证空态。提交、附件上传和验证码需单独授权与验证。

## 来源与时效

- [2.2.0 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-gSebd/releases/app-release-7nalqi0f)（历史基线见 [2.1.3](history/2.1.3/contract.md)、[2.1.2](history/2.1.2/contract.md)、[2.1.1](history/2.1.1/contract.md)）
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-gSebd)。核对 `application.status.artifactIdentity.metadataName` 与发行附件 `latestRelease.assets[].spec.artifact.metadataName` 是否一致，再检查附件的 `version` 和 `requires`。该接口随上游更新，只有附件版本与本基线一致时才可作为本版证据。
- [官方文档](https://www.halo.run/docs/plugin-contact-form)和下列指南随版本更新。无公开固定源码，升级前须复核实际注入条件、资源路径及切页行为。
- [设计表单](https://www.halo.run/docs/plugin-contact-form/form-design)
- [投放与分享](https://www.halo.run/docs/plugin-contact-form/publish-and-share)
- [API 集成](https://www.halo.run/docs/plugin-contact-form/api-integration)
