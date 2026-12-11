## 1. 后端清空接口

- [x] 1.1 `backend/apps/bug_manager/api.py` 新增 `clear_bugs() -> int`（`BugTicket.objects.all().delete()` 并返回条数），补进 `__all__` 如有。验证：`python -m pytest -c tests/pytest.ini tests/bug_ticket -q` 通过
- [x] 1.2 `views.py` 新增 `BugClearAPIView`（`operation_id="bug_ticket_clear"`，`request=None`，返回 `{"deleted": n}`），`urls.py` 增 `path("clear/", ...)` 并排在 `<int:bug_id>/` 之前。验证：`python -m manage check` 通过，`POST /api/bugs/clear/` 在集成测试里回 200
- [x] 1.3 重生成 OpenAPI 基线。验证：`python -m manage spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 后 `python -m utils.check_gates --only openapi-schema` 通过
- [x] 1.4 补接口用例（`tests/bug_ticket/api/test_bug_tickets.py`）：建两条 BUG → 清空 → 返回 `deleted=2`、列表总数 0、任务仍在；再同步可重新补录。验证：该文件全绿

## 2. 前端清空动作

- [x] 2.1 `modules/bug-manager/api.ts` 增 `clearBugs()`（`POST /bugs/clear/`，返回 `{deleted}`）；`types.ts` 增响应类型（若需要）。验证：`cd frontend; npm run typecheck` 通过
- [x] 2.2 `constants.ts` 增 `BUG_CLEAR` 文案（标题 / 正文 / 成功提示）。验证：`npx vitest run tests/bug-manager` 中常量用例通过
- [x] 2.3 `composables/useBugList.ts` 增 `clearAll()`：调用接口、提示条数、`load()`、页码回夹，并导出。验证：新增 `frontend/tests/bug-manager/p0/bug-clear.spec.ts` 覆盖成功与失败分支
- [x] 2.4 `index.vue` 在筛选行加 `ConfirmButton`「调试 · 清空」（`:disabled="!total"`），确认后调 `clearAll()` 并 `clearSelection()`。验证：同一用例断言按钮文案、禁用态与确认后调用接口

## 3. 门禁与真机验收

- [x] 3.1 门禁。验证：`python -m run check` 阻塞项全绿（含 prettier、eslint、vue-tsc、openapi-schema、linting）
- [x] 3.2 测试。验证：`python -m pytest -c tests/pytest.ini tests/bug_ticket -q` 与 `cd frontend; npx vitest run tests/bug-manager` 全绿
- [x] 3.3 真机复核：打开 `/bugs` 记录概览条数 → 点「调试 · 清空」确认 → 列表空态、概览/分布/归属归零 → 点「同步历史错误」确认能补录（不把台账留在空状态）。验证：浏览器实测 + 截图
