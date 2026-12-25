# dishes Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `dishes` |
| Documentation baseline | `1.0.5` |
| Baseline Halo requirement | `>=2.23.0` |
| Evidence | `v1.0.5` / `9640471e5f05ebd1f80f2d338b02a251e21d42d5`；2026-12-25 核对 `plugin.yaml`、`SiteRouter`、`dishes.html`、`PersistentDishesFinder` 与 `PublicApiController` 源码 |
| Skill policy | `report-only` |

## 主题接口与切面

> 源码澄清：`com.dishes.domain.finder.PersistentDishesFinder` 仅标注 `@Component`，并非 Halo `@Finder`，不向 Thymeleaf 暴露模板 Finder 对象。

### 公开路由（`route`）

- `SiteRouter` 注册 `GET` 路由：默认前台根路径为 `/dishes`，同时匹配子路径 `<basePath>/*` 以支持内置 SPA 路由回退。
- 插件设置项 `publicAccessUrl` 可自定义前台路径（支持填写相对路径或完整 URL，内部提取路径并去尾斜杠；若未配置或为 `/` 则回退 `/dishes`）。一旦配置了自定义路径，原默认 `/dishes` 不再匹配（返回 404）。
- 若站点主题启用 PJAX/Swup 无刷新导航，建议将 `/dishes`（或站点配置的自定义前缀）排除出 PJAX 接管，避免破坏独立 SPA 生命周期与静态资源加载。

### 模板覆盖与 SPA 宿主（`template`）

- `SiteRouter.renderDishesPage` 通过 `templateNameResolver.resolveTemplateNameOrDefault(exchange, "dishes")` 渲染模板，支持主题在 `templates/dishes.html` 提供覆盖模板；未覆盖时回退插件内置 `src/main/resources/templates/dishes.html`。
- 传入模板的 Model 变量：

| 变量名 | 类型 | 说明 |
| --- | --- | --- |
| `title` | `String` | 浏览器标题（默认 `家庭私厨`，取自基础设置） |
| `brandTitle` | `String` | 顶栏主标题（默认 `家庭厨房`） |
| `brandSubtitle` | `String` | 顶栏副标题 |
| `publicBasePath` | `String` | 当前生效的前台基础路径（如 `/dishes`） |
| `publicLogoUrl` | `String` | 前台 Logo URL（可为空字符串） |
| `_csrf` | `CsrfToken`（可选） | Spring Security CSRF 令牌对象（`headerName`、`token`） |

- 内置 `dishes.html` 挂载独立 Vue SPA：
  - 容器：`#app`，带 `data-dishes-site-title`、`data-dishes-brand-title`、`data-dishes-brand-subtitle` 属性。
  - 全局引导变量与 `<meta>`：`window.__DISHES_CSRF__`（及 `meta[name="dishes-csrf-header"]` / `meta[name="dishes-csrf-token"]`）、`window.__DISHES_PUBLIC_BASE__`、`window.__DISHES_PUBLIC_LOGO__`。
  - 静态资源：`/plugins/dishes/assets/dishes-frontend/assets/index.css`、`/plugins/dishes/assets/dishes-frontend/app.js`（`type="module"`）及 `/plugins/dishes/assets/dishes-frontend/logo.png`。
  - **外链字体注意**：固定版本内置 `dishes.html` 含第三方外链字体样式 `https://avrinbai.cn/themes/theme-acard/assets/styles/HarmonySanc.css?v=1.0.1`；若主题或站点启用严格 CSP，覆盖 `templates/dishes.html` 时需按站点策略评估。

### 公开 REST API（`rest-api`）

`PublicApiController` 同时映射 `/apis/plugins/dishes/public` 与 `/plugins/dishes/public` 两个前缀（返回 `Envelope<T>` JSON）：

| 方法与路径 | 用途 |
| --- | --- |
| `GET /dishes?category_id={id}` | 读取分类与菜品列表 |
| `GET /meal-orders/today?date={yyyy-MM-dd}` | 读取当日或指定日期点菜记录 |
| `GET /meal-orders/history?from=...&to=...&limit=30&offset=0` | 分页查询历史点菜记录 |
| `POST /meal-orders` | 提交点菜订单（含 `order_date`、`meal_period_code`、`remark`、`items`） |
| `GET /recommendations/random-by-period?code=...&count=5&exclude=...` | 按餐段随机推荐菜品 |
| `GET /access/status` | 查询当前访问模式与令牌有效状态 |
| `POST /access/password-verify` | 密码模式下校验访问密码并换取访问令牌 |
| `GET /csrf-metadata` | 获取 CSRF 请求头名与令牌值 |

### 访问控制与权限边界（`permission`）

- **域名白名单**：`PublicApiController` 每个公开接口均先执行 `publicDomainWhitelistService.ensureAllowed(request)`；若后台配置了前台域名白名单，非白名单来源（`Origin` / `Referer` / `Host`）会被拒绝。
- **公开/密码模式**：密码访问模式下，前台读取与提交需携带请求头 `X-Dishes-Access-Token`（通过 `POST /access/password-verify` 获取），未授权时应由界面引导至密码校验态。
- **写操作保护**：`POST /meal-orders` 与 `POST /access/password-verify` 依赖 CSRF 元数据（`window.__DISHES_CSRF__` 或 `GET /csrf-metadata`）。

## 验证边界

- 核对默认路径 `/dishes` 与自定义 `publicAccessUrl` 切换后的路由生效与旧路径 404 行为。
- 若主题覆盖 `templates/dishes.html`：验证所有引导变量（`__DISHES_PUBLIC_BASE__`、`__DISHES_CSRF__`、`__DISHES_PUBLIC_LOGO__`）完整输出，且未与主题全局样式/Swup 冲突。
- 公开模式与密码模式、域名白名单拦截、随机推荐及真实下单/企业微信通知推送需在已授权运行站点验证，未在本静态审查中执行。

## 固定来源

- [README 与配置说明](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/README.md)
- [plugin.yaml 清单与 Halo 要求](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/resources/plugin.yaml)
- [1.0.5 发行说明](https://github.com/Avrinbai/halo-plugin-dishes/releases/tag/v1.0.5)
- [SiteRouter.java](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/java/com/dishes/SiteRouter.java)、[dishes.html](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/resources/templates/dishes.html)
- [PublicApiController.java](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/java/com/dishes/api/PublicApiController.java)、[PersistentDishesFinder.java](https://github.com/Avrinbai/halo-plugin-dishes/blob/9640471e5f05ebd1f80f2d338b02a251e21d42d5/src/main/java/com/dishes/domain/finder/PersistentDishesFinder.java)
