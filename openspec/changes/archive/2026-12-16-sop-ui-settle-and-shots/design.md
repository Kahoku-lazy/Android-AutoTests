## Context

- 2026-12-16 全量 33 次执行共 32 次完成、1 次 provider 失败；0033/0034 多次在加载圈期间重复点击，0032 需先点具体灯效才能打开保存快照弹窗。
- 报告 JSON 的 `summary.screenshots` 与 `sum(steps[].images)` 相等（如任务 432 为 54 张），所有截图都已在报告数据中；问题出在 `viewer/frames.ts` 的配对规则只保留动作前截图与验收块一张，且 `ReportFrames.vue` 按子目标/角色分组。
- 工具层目前 tap/swipe 等在动作完成后立即返回；`with_screen` 直接读取动作后画面，没有固定等待。

## Goals / Non-Goals

**Goals:**

- 状态变更动作后固定等待 1.5 秒，降低加载期间连续操作概率。
- 补齐 govee-home 实测业务要点，尤其快照前置条件、自动播放保存/开关/删除和加载/网络异常处理。
- 截图页展示每一步的每张图，按模型执行顺序排列，带步骤与角色信息。

**Non-Goals:**

- 不改报告 schema、媒体接口或截图存储格式。
- 不改只读工具和 `adb_app_start` 的等待策略；不引入自动点击拦截。
- 不重跑或修改已有报告的截图内容。

## Decisions

**D1 1.5 秒延迟放在 UI 动作成功路径。**

在 `tools.py` 定义 `ACTION_SETTLE_S = 1.5`，`_action_reply` 在生成动作结果后等待 1.5 秒（`with_screen=true` 时先截取动作后画面，再等待返回，避免错过瞬时弹窗）；`adb_input_text` 成功后同样等待。该延迟覆盖 tap/swipe/long_press/press_key/input_text；不覆盖截图、点阵、dump_ui 和 app_start（后者已有 1200ms 就绪稳定窗口）。失败路径直接返回。

**D2 截图页新增全量时间序构建器并按子目标分组。**

`frames.ts` 新增 `buildChronologicalFrames(phases, steps)`，按 `steps[].index` 排序并逐张展开 `images`。由 `phases[].blocks[].items` 建立步骤到角色、子目标、前置意图和验收断言的映射；纯截图/点阵/动作带图都生成帧。新增 `buildPhaseScreenshots` 按报告 `phases[]` 顺序分组，组内保持全量时间序；不属于任何子目标的截图进入兜底分组。旧的 `buildPhaseFrames` 保留导出以兼容已有调用与测试，但查看器改用新构建器。`ReportFrames.vue` 按子目标分段展示全量截图并显示总数，分组标题为带 `aria-expanded` 的折叠按钮并提供全部收起/展开；`FrameCard` 增加步骤号，`FrameDetail` 增加步骤/子目标/角色信息。

**D3 技能补充以实测证据为准。**

`govee-home/SKILL.md` 补充定时间页停留、颜色/场景模式判断、快照需先点具体灯效、自动播放保存/添加/开关/删除、网络异常页、趣味灯光加载等；`ui-execution/SKILL.md` 的加载态硬约束继续作为通用兜底。

## 模块防火墙自检

- 只改 `ae_harness` 工具、`backend_bridge` 技能正文和 `report-generator` 查看器；不改后端 API/schema/BFF 数据。
- 前端只读文档与媒体接口，不直连 app 或写业务数据。
- 验证：相关 pytest、frontend frames vitest、`python -m run check`、`openspec validate --strict`。

## Risks / Trade-offs

- [固定 1.5 秒会增加每个动作的工具耗时] → 只作用于会改变 UI 的动作，读取类不加；用加载等待换减少重复操作与重试。
- [全量截图数量大（长报告 160+ 张）] → 复用 `FrameCard` 现有 IntersectionObserver 懒加载，不在打开报告时一次性请求全部图片。
- [旧 `buildPhaseFrames` 保留可能造成两套逻辑] → 查看器只使用新构建器，旧函数保留兼容，后续可清理。
