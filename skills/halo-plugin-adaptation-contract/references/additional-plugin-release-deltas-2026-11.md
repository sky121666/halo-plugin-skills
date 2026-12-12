# 其他 Halo 插件的版本变化与适配影响

**2026-11-06** 核查时，以下七个插件尚无专属技能。本页仅记录指定版本区间内的官方功能变化、选定固定源码和主题影响。当时未运行插件业务、数据写入、通知或认证测试。

**2026-12-13** 补记：[文章限制阅读 Pro](../../halo-plugin-restricted-reading/SOURCE.md) 和 [SEO 工具集](../../halo-plugin-seo-tools/SOURCE.md) 已有专属技能。下文保留原核查范围。

## 版本与最低要求

| Canonical plugin ID | 对比版本 | 目标版最低 Halo | 来源粒度 |
| --- | --- | --- | --- |
| `PluginBytemd` | 1.9.0 → 1.10.0 | `>=2.26.0` | 正式 release、固定 manifest、Markdown 插件及附件插图代码 |
| `content-tools` | 1.8.0 → 1.9.0 | `>=2.26.0` | 正式 release、固定 manifest 与内容片段说明 |
| `data-studio` | 1.0.0-alpha.9 → 1.0.0 | `>=2.27.0` | 正式 release、固定 manifest、README 与编辑器选定实现 |
| `dishes` | 1.0.3 → 1.0.5（含 1.0.4） | `>=2.23.0` | 两版 Store 发布说明、1.0.5 固定 manifest、公共控制器及请求代码 |
| `mcp-server` | 1.3.2 → 1.3.3 | `>=2.26.0` | 正式 release、固定 manifest 与文章／页面工具 schema |
| `restricted-reading` | 1.9.3 → 1.9.4 | `>=2.26.0` | 官方 Store 的版本专属发行页；没有固定公开源码证据 |
| `seo-tools` | 1.10.1 → 1.11.0 | `>=2.26.0` | 官方 Store 的版本专属发行页及当前社交媒体指南；没有固定公开源码证据 |

评论组件 3.3.2 → 3.5.0 的功能、样式及 Halo 2.27 要求已由[专属技能契约](../../halo-plugin-comment-widget/references/contract.md)维护，不在此重复。主题最低版本与各可选插件要求分别判断。

## PluginBytemd 1.10.0

- **已发布变化**：支持标题末尾 `{#id}` 自定义 ID，预览和保存内容均生效；附件库插入图片优先使用替代文本。最低 Halo 从原区间的 2.25 提高到 2.26。
- **固定源码**：`pluginSlug()` 启用 `rehype-slug-custom-id` 的 `enableCustomId`；附件插入优先取 `attachment.alt`，否则取 `mediaType`，再为空字符串。
- **主题影响（推断／待验）**：目录与锚点脚本应使用最终标题元素 ID，避免重新生成 ID 覆盖作者指定值；保留正文图片 `alt`。编辑器功能本身不需要新增主题配置。
- **验收面**：显式 ID、普通标题、重名标题的实际输出与目录跳转，以及有／无替代文本图片；比较编辑预览、保存后前台和重新打开内容。未声称重复 ID 会被某种固定策略自动去重。
- 来源：[1.10.0 发布](https://github.com/halo-sigs/plugin-bytemd/releases/tag/v1.10.0)、[manifest](https://github.com/halo-sigs/plugin-bytemd/blob/29ba92055b62434bd5211cea8ea15fce9b628ca2/src/main/resources/plugin.yaml)、[标题插件](https://github.com/halo-sigs/plugin-bytemd/blob/29ba92055b62434bd5211cea8ea15fce9b628ca2/console/src/plugins/index.ts)、[附件插入](https://github.com/halo-sigs/plugin-bytemd/blob/29ba92055b62434bd5211cea8ea15fce9b628ca2/console/src/components/bytemd.vue)。

## content-tools 1.9.0

- **已发布变化**：新增可复用内容片段，编辑器选区可保存为片段，可从 `/`、`、` 或插入菜单检索插入，支持中文、全拼和拼音首字母搜索。当前功能只对超级管理员开放。
- **关键语义**：插入的是片段当时内容的快照；以后修改片段不会同步更改已经插入的文章。不得把它当成主题运行时 include 或全站实时内容组件。
- **主题影响（推断／待验）**：输出仍进入文章正文，沿用正文排版；应检查插入后图片、代码块等实际使用节点的渲染。已有格式转换仍可能损失部分格式，不把 1.9.0 描述成无损转换。
- **验收面**：保存选区、检索、插入、保存重开及正文显示；超级管理员与其他角色入口分别核对。管理片段是内容写入，不由读取本页获得授权。
- 来源：[1.9.0 发布](https://github.com/ruibaby/plugin-content-tools/releases/tag/v1.9.0)、[manifest](https://github.com/ruibaby/plugin-content-tools/blob/9c1430dda0ef3aa6784a5f9fab1e78616b770e70/src/main/resources/plugin.yaml)、[固定功能及权限说明](https://github.com/ruibaby/plugin-content-tools/blob/9c1430dda0ef3aa6784a5f9fab1e78616b770e70/README.md)。

## data-studio 1.0.0

- **已发布变化**：从 alpha.9 到正式版增加 JSON／树形双模式、模型校验和切换保留草稿；新建资源按模型必填字段及默认值生成模板。工作区分组、摘要、批量操作、小屏布局、未保存提醒与导入错误提示同步改进。最低 Halo 提高到 2.27。
- **边界**：这是 Console 内维护模型数据的工具，没有发布证据表明该版新增主题 Finder／前台组件；无需为了此升级在主题新增入口。模型校验不等于跨资源业务一致性验证，也不等于自动迁移已有数据。
- **验收面**：合法／非法 JSON、切换模式草稿、保存和放弃提示、模板默认值、导入错误与批量操作。任何模型写入、导入或删除仍按相应对象的授权与恢复计划执行；本页未执行这些操作。
- 来源：[1.0.0 发布](https://github.com/halo-sigs/plugin-data-studio/releases/tag/v1.0.0)、[manifest](https://github.com/halo-sigs/plugin-data-studio/blob/6920fb3dc114b00bf9fd4fe58b0743e94210cb44/src/main/resources/plugin.yaml)、[用途边界](https://github.com/halo-sigs/plugin-data-studio/blob/6920fb3dc114b00bf9fd4fe58b0743e94210cb44/README.md)、[编辑器实现](https://github.com/halo-sigs/plugin-data-studio/blob/6920fb3dc114b00bf9fd4fe58b0743e94210cb44/ui/src/components/DataEditor.vue)。

## dishes 1.0.4–1.0.5

- **1.0.4 变化**：前台优先使用 `/apis/plugins/dishes/public`；兼容 `/plugins/dishes/public` 时刷新 CSRF 并重试，错误区分 CSRF、403 和网关情形。新增通知公网访问地址；企微卡片及图片链接优先采用该配置，其次按请求上下文推断，减少指向私网地址的问题。未配置白名单时限制浏览器跨站写请求。
- **1.0.5 变化及固定实现**：继续修复收到 HTML 而非 JSON 的问题。前端通过 `/access/status` 探测前缀，缓存已选前缀；显式 `VITE_API_PREFIX` 配置时不会自动切换。服务端控制器同时注册上述两个公共前缀。
- **主题影响（推断／待验）**：只链接插件页面的主题通常无需额外接口代码；自行嵌入点菜客户端或代理路径时，应核对前缀、响应类型、Cookie／访问令牌和 CSRF 恢复，不能把 HTML 登录页当 JSON 成功。保留域名白名单及服务端约束，不为解决 403 关闭站点安全策略。
- **验收面**：新旧前缀、缓存前缀、显式配置、失败后恢复、反代及独立前台域名；通知链接和真实通知发送分开验证。上游建议升级后硬刷新；重启容器、改白名单／公网地址及发送通知属于另行授权的操作，不因说明自动执行。
- 来源：[1.0.4 发行](https://www.halo.run/store/apps/app-espsmupa/releases/app-release-vhtj9qss)、[1.0.5 发行](https://www.halo.run/store/apps/app-espsmupa/releases/app-release-efln0auz)、[manifest](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/resources/plugin.yaml)、[公共控制器](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/java/com/dishes/api/PublicApiController.java)、[请求与前缀探测](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/web-frontend/src/api/http.ts)。

## mcp-server 1.3.3

- **已发布变化**：引导 AI 客户端默认创建 HTML 内容，以便 Halo 内建富文本编辑器预览与编辑；这不是新增主题页面或强制把历史内容转为 HTML。
- **固定契约**：`DEFAULT_RAW_TYPE = "html"`。新内容建议提供正文 HTML 片段，不包含整页 `html/head/body` 或 `script/style` 标签；Markdown 需要明确需求或已确认对应编辑器。文章／页面更新已有内容时，工具说明要求复用读取结果的 `rawType`；仅改元数据应省略 `raw`，`content/rawType` 仅在提供 `raw` 时有效。
- **主题影响（推断／待验）**：主题继续消费渲染后的正文，避免二次 Markdown 渲染或插入整页 HTML。验收要包含 MCP 生成内容在编辑器重开、前台展示与后续编辑保持格式；这些写入需要独立授权，工具可见不代表可以发布。
- 来源：[1.3.3 发布](https://github.com/halo-dev/plugin-mcp-server/releases/tag/v1.3.3)、[manifest](https://github.com/halo-dev/plugin-mcp-server/blob/217dae0151a43f0f63ed6be072e0718a39f393d1/src/main/resources/plugin.yaml)、[格式默认值](https://github.com/halo-dev/plugin-mcp-server/blob/217dae0151a43f0f63ed6be072e0718a39f393d1/src/main/java/run/halo/mcpserver/tools/ToolSupport.java)、[文章工具](https://github.com/halo-dev/plugin-mcp-server/blob/217dae0151a43f0f63ed6be072e0718a39f393d1/src/main/java/run/halo/mcpserver/tools/PostTools.java)、[页面工具](https://github.com/halo-dev/plugin-mcp-server/blob/217dae0151a43f0f63ed6be072e0718a39f393d1/src/main/java/run/halo/mcpserver/tools/SinglePageTools.java)。

## restricted-reading 1.9.4

- **已发布变化**：口令编辑支持回显与显示切换，描述改为选填；修复首页等其他页面引用受限文章／自定义页时的白屏，修复同时拥有阅读限制管理和内容编辑权限的用户无法配置口令的问题。发行说明还称修复已知安全问题，但未披露可据以确定的完整细节。
- **主题影响（推断／待验）**：不只检查详情页，还需检查首页卡片、摘要和其他引用受限正文的位置，验证页面可渲染且授权边界仍有效；不能为避开白屏直接读取或展示未过滤正文。口令回显是管理编辑能力，不是可公开输出的主题字段。
- **验收面**：匿名、已授权、失效／错误口令、文章／自定义页及跨页面引用；配置入口权限与实际阅读权限分别检查。未取得固定公开源码，未声称安全修复或所有内容途径已被实测覆盖；使用文档入口本次返回 502，不能据此补造 Finder、标签或接口。
- 来源：[1.9.4 官方发行与 Halo 要求](https://www.halo.run/store/apps/app-TzRqd/releases/app-release-cpmg1563)、[官方文档入口（可变）](https://app-docs.halo.run/docs/plugin-restricted-reading)。

## seo-tools 1.11.0

- **已发布变化**：新增无需许可证的免费能力，包括 SEO 检查、页面分析、社交分享、结构化数据和重定向。免费模式显示最近 7 天搜索／爬虫记录，每日手动推送 10 条；许可模式支持最长 90 天统计、不限手动推送及文章自动推送，爬虫历史仍受保留策略约束。发布与更新的自动推送可分别开关。
- **依赖及运维变化**：最低 Halo 提升到 2.26，免费功能还要求应用市场插件 `>=1.19.0`。许可证失效转为免费模式并保留配置／数据；SQLite 自动备份与自动恢复已移除，旧备份文件保留。这不意味着删除数据或要求主题提高最低版本，备份安排属于独立运维事项。
- **主题影响（推断／待验）**：免费功能开放后，更应核对主题与插件是否重复输出 OpenGraph、X Card、结构化数据等。依据实际开启能力指定输出责任；不能因为插件已安装就一概禁用主题 SEO，也不能同时无条件生成重复标签。微信公众号分享仍有账号认证／接口权限条件，不能把免费版理解为免除外部平台条件。
- **验收面**：有效／失效许可下功能与额度提示、源 HTML 的重复标签、分享元数据、重定向行为及已授权的推送；本页没有配置密钥、触发推送、执行备份或认证外部分享。
- 来源：[1.11.0 官方发行](https://www.halo.run/store/apps/app-FNGbT/releases/app-release-0pbjuymk)、[社交媒体功能指南（可变）](https://www.halo.run/docs/plugin-seo-tools/usage/smo)。

## 维护与验证限制

GitHub 五项使用上述 commit 固定证据；Store 两项使用版本专属发行页面。固定源码只检查与本次变化有关的表面，不构成完整安全审计。页面被缓存时以当天实际官方发行内容和已核对的标签为准；不得把网页显示旧版本误写成当前插件已降级。

本页遵循 `report-only` 策略。目标项目的修改、安装、配置和端到端结论仍由该项目的授权及验收证据决定。`check-halo-contracts.py` 校验[活跃索引](plugin-skill-index.md)及各技能的契约结构。本页的历史版本、插件 ID 和来源链接需另行核对，不能据此推断运行时兼容性。
