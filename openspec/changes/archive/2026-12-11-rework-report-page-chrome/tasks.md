## 1. 后端：用例信息进 meta

- [x] 1.1 `report_inventory.py`：SOP 行补 `orchestration`（查询列 + 行字典 + item）
- [x] 1.2 `report_documents.py`：新增 `report_row()`，`visible_report` 复用；`_meta_part` 输出 `case`；`document_part(row=...)`
- [x] 1.3 `views.py`：文档与媒体视图只查一次行
- [x] 1.4 测试：`meta.case` 字段齐全、旧报告无 case 时不报错

## 2. 前端：页头与指标

- [x] 2.1 `WorkbenchHeader.vue` 增加 `#title-extra` 插槽
- [x] 2.2 `viewer/index.vue`：标题改用例名、标题后缀放编排标签、返回按钮移入内容区首行
- [x] 2.3 `viewer/index.vue`：六项指标换 `KpiCard`（flat + 形状 + 语义色），布局 `.kpi-row`
- [x] 2.4 `viewer/types.ts`：`ReportMetaPart.case`

## 3. 字体与字号

- [x] 3.1 `viewer/index.style.css`：去掉等宽字体，统一鸿蒙
- [x] 3.2 字号三档：标题 18 粗体、正文 16 常规、标签 14 常规
- [x] 3.3 `StepCard.vue` / `ReportTree.vue` / `FrameCard.vue` / `FrameDetail.vue` 同步

## 4. 规则与测试

- [x] 4.1 `.agents/rules/frontend/layout.md` + `frontend/AGENTS.md` 索引
- [x] 4.2 `viewer` 用例：标题含用例名与编排标签、页头无返回按钮、返回按钮在内容区
- [x] 4.3 门禁：ruff / pytest / typecheck / lint:styles / eslint / prettier / `python -m run check`
- [x] 4.4 真实页面截图核对字号与卡片
