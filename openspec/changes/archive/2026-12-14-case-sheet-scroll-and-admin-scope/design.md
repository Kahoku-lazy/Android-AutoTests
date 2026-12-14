## Context

用例项目表把整页放在 `.doc-page--fixed`（`overflow: hidden`）里，`.doc-body` 是 `flex-direction: column` 的滚动容器。表纸 `.ac-table-wrap.sketch-sheet` 带 `overflow: hidden`，作为 flex 子项时自动最小尺寸变成 0，于是被压缩到「剩余高度」；表体内容（734px）比容器（533px）高，直接被裁掉，纵向滚动条不存在，横向滚动条被压在容器底部之下。对照 `/bugs`、`/reports`：它们的表纸没有 `sketch-sheet` 的 `overflow: hidden`，最小尺寸保持 auto，因此改成整页滚动也各有各的表现。

## Goals / Non-Goals

**Goals**

- 表纸在数据多时仍可完整浏览：纵向能到底、横向能到最右、表头不丢。
- 超管看得到并能操作全部账号的用例项目。
- 列表能区分项目归属。

**Non-Goals**

- 不改列定义、分组/筛选/视图保存逻辑。
- 不改 `/bugs`、`/devices`、`/reports` 等其它表格页的滚动策略。
- 不收紧非超管「按 URL 直接打开他人项目表」的既有读取路径（`_visible_project` 当前忽略归属）；这是既有授权洞，另行立项。
- 不加只读态 UI（需求方选择读写全开）。

## Decisions

### D1 表内滚动 + 表头吸顶（而非整页滚动）

把剩余高度交给表纸：`.case-sheet-page .doc-body > .ac-table-wrap` 设 `flex: 1 1 auto; min-height: 0`，`AppTable` 传 `height="100%"`，由 Element Plus 负责「固定表头 + 表体滚动 + 横向滚动条」。理由：横向滚动条与表头同住一屏，不需要先滚到页面底部才能拖动；`/cases/projects/:id` 的控制区与表是一个整体，整页滚动会把控制区推出视野。备选「整页滚动」改动更小，但最后一列要滚到底才能看到，正是当前抱怨的点。

### D2 范围判定放 View 层，api 层只收 `include_all`

`backend/shared/users.py` 已有 `is_superuser(user_id)`，且 `ops_console` 已按它做超管判定。`CaseProjectViewSet` 每个动作统一算一次 `include_all=is_superuser(uid)` 往下传；`api.py` / `api_projects.py` / `api_rows.py` 不 import 鉴权，保持「View 只分发、写库走 api」的分层。

### D3 超管读写全开，项目归属不变

`get_project(include_all=True)` 跳过 `created_by` 过滤；写操作沿用同一路径，`CaseProject.created_by` 在更新时不改，行级 `created_by` 记为实际操作者（超管）。这样「谁的项目」不被管理动作污染，审计仍可追溯。

### D4 创建者展示名在 api 层批量解析

`list_projects()` 用 `usernames_by_id()` 一次查完所有创建者名，避免逐条 `resolve_username()` 造成 N+1；单项（创建/更新）走 `resolve_username()`。

## Risks / Trade-offs

- **超管误删他人项目**：删除仍走确认框；风险与其它后台一致，不在本次加二次校验。
- **`_visible_project` 不做归属校验**：非超管拿 URL 仍能读他人表（存量洞）。本次只补超管路径，不收紧读取，避免打断既有任务/导入链路；已在 Non-Goals 记录，建议单开授权收口单。
- **表纸高度依赖父容器链**：`.doc-body` 若未来改成非 flex，表内滚动会失效。用浏览器量 `clientHeight/scrollHeight` 做回归断言。

## Migration Plan

1. 后端先加 `include_all` 参数并补测试（非超管行为不变，可独立回滚）。
2. 前端表纸改 flex 尺寸 + `height="100%"`，逐页量高度。
3. 列表加创建者（依赖后端字段，需与后端同批发布）。
4. 回滚：三部分互不耦合，可单独 revert。

## Open Questions

- 无（写权限与创建者展示已由需求方确认）。
