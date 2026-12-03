# Backend AGENTS.md

> 层级：根 `AGENTS.md` → **本文件** → [backend/apps/AGENTS.md](apps/AGENTS.md) → `.agents/rules/backend/module-rules/`
> 范围：`apps/`、`gateway/`、`shared/`、`config/`、`models/`。进某个 app 前先读同名 `module-rules`。

**口诀**：View 只分发，写库走 api，跨模块不碰内部实现。
**完成**：`manage.py check` 和 ruff 通过不算完成，相关测试和契约也要对齐。

## 1. 分层与契约

1. **写库路径**：View / Tool → `api.py` → ORM。跨 App 可以读 Model，跨 App 写必须走对方 `api.py`。
2. **严禁**跨 App 内部实现 import。
3. 响应信封只有 `{status, data}` / `{status, message}`。HTTP JSON 用 **snake_case**，camelCase 转换在前端。
4. **信封特例**：无。不要恢复已退役的报告 csv/md 下载端点。助手对话栏日志的 ticket 读取保持 `FileResponse` 附件语义（`assistant-log-ticket`）。
5. 改路径或字段时，前端 api 层和本 App Serializer 一起改。

## 2. 协议

**HTTP**：`urls.py` 是路径真相源 → View/ViewSet → Serializer → `api.py`。

- 身份是 `request.user_id`，由 `backend/gateway/middleware.py` 的 `JWTAuthenticationMiddleware` 从 `Authorization: Bearer` 的 `sub` 注入。
- 公开路径以 `_is_public()` 的 `PUBLIC_PREFIXES` 为准，本文件不另立清单。当前有：`/api/auth/login`、`/api/auth/register`、`/api/auth/refresh`、`/admin/`、`/static/`、`/media/`、`/api/schema/`、`/api/swagger/`。`/api/auth/*` 不是通配，`logout` 和 `me` 仍要 JWT。
- 另外三条免 JWT，但不在 `PUBLIC_PREFIXES`：`RETIRED_AUTH_PATHS`（已退役的 5 条 `/api/ai/auth/*`，直接放行）、`_is_log_ticket()`（助手日志一次性 ticket 的 GET）、`DRAIN_PATH`（`/api/system/drain/`，仅回环地址）。
- 中间件只校验 `/api/` 前缀，其它路径直接放行。
- 错误带 HTTP 状态码（400/401/403/404/409/500）。停用账号另带 `code=account_disabled`。

**WS**：Consumer 必须在 `backend/gateway/routing.py` 注册。当前 `websocket_urlpatterns` 为空，任务进度和列表走 HTTP 轮询。知识助手的实时语音和文字问答已下线，不要自行加回。空清单留着，是为了 `backend/config/asgi.py` 的装配保持稳定。新增 WS 先走 OpenSpec。

**AI**：Tool 只调各模块 `api.py`（同进程直调，无 SSE）。平台无外部 KV：Redis 已退役，吊销记录落库，channel layer 用内存实现。

## 3. 关单前

```
[ ] python manage.py check
[ ] makemigrations --check（动了 Model 才跑）
[ ] ruff check + ruff format --check（相关路径）
[ ] python -m pytest -c tests/pytest.ini -m "unit or integration"（涉及接口再加 api）
[ ] 写库只经 api；无跨模块内部 import
[ ] 信封与 snake_case；写失败有 message/日志（模块特例见 module-rules）
[ ] 跨模块改动跑 python utils/gen_arch_stats.py --check-boundaries
[ ] 自评：删掉这个 App，其它 App 是否只经 api 或只读 Model 受影响？写操作是否 View 和 Tool 共用同一个 api？diff 每一行能否追溯到需求？
```
