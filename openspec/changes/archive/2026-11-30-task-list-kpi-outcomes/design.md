## 决策

### 1. 口径放服务端还是前端

`success_rate` 是跨页面可复用的指标，口径必须只有一个真相源，因此改在 `backend/apps/task_list/api.py::_status_buckets`，前端只负责展示与派生。

`_status_buckets` 现在：

```python
finished = max(total - running - pending, 0)      # 旧：把取消/中断算作已结束
rate = round(success / finished * 100, 1) if finished else 0.0
```

改为：

```python
failed = counts.get(TaskStatus.FAILED, 0)
finished = success + failed                        # 新：执行完成
rate = round(success / finished * 100, 1) if finished else 0.0
```

`total` 不变（仍是全部状态计数之和）。`running` / `pending` / `interrupted` / `cancelled` 原样返回，前端用它们派生「执行中（含待执行）」与「失效」。

### 2. 「执行完成」= 成功 + 失败

用户原话是「添加一个卡片记录执行完成的任务数量」。在现有状态机里，"跑完且出结果"只有成功与失败两态；取消与中断是没跑完就结束的，单独归到「失效任务」。因此 **执行完成 = success + failed**，与成功率的分母严格同源：`完成数 × 成功率 = 成功数`。若后续要改成"只算成功"，只需把 `executedCount` 改成 `stats.success`，卡片子标题同步。

### 3. 前端派生而非新增接口字段

五项指标里有三项能在已有字段上直接相加（`running+pending`、`interrupted+cancelled`、`success+failed`），不需要扩接口。派生逻辑放 `helpers/task-stats.ts`，组件只渲染（Vue 硬性规范：组件只渲染、算法下沉 helpers）。

### 4. 空态与除零

- 执行完成 = 0 → 成功率 `—`（沿用既有规则，不显示 0%）。
- 其它四张卡片在无数据时显示 0，子标题仍显示构成（如「取消 0 / 中断 0」），便于核对总数与分项对得上。

### 5. 兼容性

响应字段不增不减，只有 `finished` 的取值语义变化（由「总数−运行−待执行」变为「成功+失败」）。已核对该字段只有任务清单页消费，仪表盘与报告页不受影响。旧的 `finished` 用法（子标题「成功 X / 已结束 Y」）被新的五卡片子标题取代。

### 6. 视觉

沿用 KpiCard 与试点字体；卡片顺序按「总量 → 结果 → 质量 → 进行中 → 异常」：总任务、执行完成、成功率、执行中、失效任务。模块色分别取 `--c-ai` / `--c-device` / `--c-case` / `--c-workflow` / `--c-runner`，形状按 square / circle / diamond / triangle / square，倾斜沿用 `TILTS` 轮转。

## 验证

1. `pytest tests/task/api/test_task_stats_buckets.py`（新增，纯函数）
2. `python manage.py check`
3. `npm run lint:styles` + `npx vue-tsc --noEmit`
4. 真实页面截图：五项指标与子标题；造数覆盖「取消/中断不计入成功率」
