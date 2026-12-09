# 前端页面矩阵

> 本表是路由页验收的唯一清单。新增路由必须同时更新本表，`node tests/check-page-matrix.mjs` 会校验。

## 路由清单（20 条，18 个页面组件）

| 路由 | 模块 | 页面 | 入口 | 类型 |
| --- | --- | --- | --- | --- |
| `/login` | 共享 | LoginView | 未登录跳转 | 公共 |
| `/dashboard` | Dashboard | index | 侧栏 | 主页面 |
| `/ai-assistant` | AI 助手 | index（聊天/配置） | 侧栏；`?mode=config` 切配置 | 主页面 |
| `/ai-assistant/evals` | AI 助手 | evals | 配置模式「评测」 | 隐藏子页 |
| `/ai-assistant/eval-cases` | AI 助手 | eval-cases | 评测「编辑题库」 | 隐藏子页 |
| `/devices` | 设备管理 | index | 侧栏 | 主页面 |
| `/serial-log` | 串口日志 | index（端口/关键词） | 侧栏 | 主页面 |
| `/knowledge-search` | 知识库 | index（提问/评测） | 侧栏 | 主页面 |
| `/tasks` | 任务清单 | index | 侧栏 | 主页面 |
| `/cases` | 用例管理 | ProjectList | 侧栏 | 主页面 |
| `/cases/projects/:projectId` | 用例管理 | ProjectSheet | 项目卡 | 隐藏子页 |
| `/cases/projects/:projectId/files/:fileId` | 用例管理 | —（重定向到项目表） | 文件入口兼容 | 重定向 |
| `/bugs` | BUG 单 | index | 侧栏 | 主页面 |
| `/reports` | 测试报告 | index | 侧栏 | 主页面 |
| `/reports/:run/:name` | 测试报告 | viewer | 列表行 | 隐藏子页 |
| `/ops/users` | 运营 | index | 侧栏（operator） | 主页面 |
| `/ops/model-configs` | 运营 | model-configs | 侧栏（operator） | 主页面 |
| `/dev/controls` | 共享 | DevControls | 仅 DEV | 开发页 |
| `/` | 共享 | —（重定向到 `/dashboard`） | 根路径 | 重定向 |
| `/:pathMatch(.*)*` | 共享 | NotFound | 兜底 | 404 |

## 页内子视图

| 页面 | 子视图 | 切换方式 |
| --- | --- | --- |
| `/ai-assistant` | 聊天模式 / 配置模式 | `?mode=config` + FilterTabs |
| `/serial-log` | 无线端口 / 日志关键词 | FilterTabs boxed |
| `/knowledge-search` | 提问 / 自动评测 | FilterTabs boxed |
| `/reports` | 全部 / SOP / 智能体 | FilterTabs solid |
| `/reports/:run/:name` | 报告 / 概览 / 阶段 / 轨迹 / 事件流 / 原始记录 | FilterTabs solid |

## 覆盖弹层

设备网络连接/断开、设备操作、BUG 详情、运营用户抽屉、任务创建、用例选择、用例行抽屉、助手编辑、SOP 编辑、确认/表单弹窗。

## 验收要求

- 18 个页面组件全部 1440 / 1280 截图。
- 20 条路由全部可达或被明确标记为重定向/404。
- 隐藏子页（evals、eval-cases、case sheet、report viewer）不得漏截。
