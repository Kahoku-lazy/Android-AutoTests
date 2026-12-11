## 1. 创单前实时校验设备

- [x] 1.1 `task_list/views.py`：新增 `_require_connectable_device()`，提交与重跑都校验 adb 当前可连接序列号
- [x] 1.2 `TaskCreateDialog.vue`：提交前重新拉一次设备列表，选中设备不在列表里就停在弹窗内提示
- [x] 1.3 实测：`POST /api/tasks/submit/` 带已拔掉的 `RF8N21MSW7A` → 400 `{"status":false,"message":"选中的设备已断开，任务无法开始"}`；换成 `R5CT62RH88F` 后不再被这条拦下

## 2. 取消也产报告

- [x] 2.1 `bound_sop.py`：`RunCancelled` 走 `capture.abort()`，写出带「运行中断」标注的部分报告并回调 `on_abort`
- [x] 2.2 `bound_sop.py`：中断标记改为在 `_aligned.end()` 之前写入，保证落盘
- [x] 2.3 `report_model.py`：`run.运行中断` 存在时 verdict 改为「运行中断：原因」、`ok=false`
- [x] 2.4 `task_runner.py` + `api.attach_run_report()`：取消分支把报告定位、用量与费用写进任务结果；任务已被取消接口置终态时用 `attach_run_report` 补写，不改终态
- [x] 2.5 实测：任务 321/323 取消后 `result` 带 `report_run/report_name/report_path`，报告里有已执行的阶段与调用

## 3. 项目卡片标题与删除键

- [x] 3.1 `SketchCard.vue`：标题与图标同一行（`.sketch-card__head`），图标不再独占一行
- [x] 3.2 `SketchCard.vue`：删除键改为通用垃圾桶图标 + 红色填充，保留 `aria-label` 与确认弹窗
- [x] 3.3 `lucide-registry.ts`：登记 `Trash2`
- [x] 3.4 实测：标题与图标垂直中心差 < 8px、标题距图标 8px；删除键背景 `rgb(178, 56, 56)`、内含 `<svg>`

## 4. 门禁

- [ ] 4.1 `pytest tests/task tests/report`、ruff、engines 风格与 docstring 检查
- [ ] 4.2 前端 `vitest` / typecheck / lint:styles / prettier
- [ ] 4.3 `python -m run check` 34/34
