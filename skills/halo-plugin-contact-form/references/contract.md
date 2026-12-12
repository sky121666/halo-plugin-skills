# PluginContactForm Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方发行说明、商店元数据和当前文档，未在目标站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginContactForm` |
| Documentation baseline | `2.1.1` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | 2026-12-13 核对官方发行 `2.1.1` 与当前主题文档；无公开固定源码 |
| Skill policy | `report-only` |

## 主题接口

- 嵌入时每个页面只保留一份完整加载脚本。仅复制表单元素、手动弹窗或悬浮按钮时，先确认页面已加载对应脚本。站内使用相对地址，换页时复用加载器。
- 自动展示按路径和展示方式判断。分别检查精确路径 `/contact` 和包含子路径的 `/products/**`。同一位置、同一展示方式有多个候选时，优先级数值较小的排在前面。
- 表单的稳定标识 `name` 与链接路径 `slug` 用途不同。读取已发布表单用 `GET /apis/api.forms.halo.run/v1alpha1/forms/{name}/by-name` 或 `GET /apis/api.forms.halo.run/v1alpha1/forms/{slug}`。字段变更重新发布后，重新获取接入示例。
- 自定义页面按稳定标识读取后，使用返回的最新 `slug` 和当前 `revisionHash` 提交到 `POST /apis/api.forms.halo.run/v1alpha1/forms/{slug}/submissions`。同一次提交因网络异常重试时复用原请求和 `Idempotency-Key`，修改答案后再创建新的提交尝试。
- 2.1.1 缓存跟踪和自动显示配置，相关配置变化时使缓存失效，重建时排除软删除资源。主题不要长期保存首次响应中的显示配置。

## 验证边界

从匹配路径切至不匹配路径再返回，核对脚本数量、展示位置和旧弹窗清理。用未发布、下线或删除的表单验证空态。提交、附件上传和验证码需单独授权与验证。

## 来源与时效

- [2.1.1 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-gSebd/releases/app-release-tubjbpho)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-gSebd)。核对 `application.status.artifactIdentity.metadataName` 与发行附件 `latestRelease.assets[].spec.artifact.metadataName` 是否一致，再检查附件的 `version` 和 `requires`。该接口随上游更新，只有附件版本与本基线一致时才可作为本版证据。
- [官方文档](https://www.halo.run/docs/plugin-contact-form)和下列指南随版本更新。无公开固定源码，升级前须复核实际注入条件、资源路径及切页行为。
- [投放与分享](https://www.halo.run/docs/plugin-contact-form/publish-and-share)
- [API 集成](https://www.halo.run/docs/plugin-contact-form/api-integration)
