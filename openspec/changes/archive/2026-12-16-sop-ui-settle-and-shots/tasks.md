## 1. 动作延时与技能

- [x] 1.1 `tools.py` 增加 `ACTION_SETTLE_S = 1.5`，在 tap/swipe/long_press/press_key 的 `_action_reply` 及 `adb_input_text` 成功路径等待 1.5 秒；with_screen 先取动作后截图再等待，只读工具不等待。
- [x] 1.2 完善 `govee-home` 技能：快照前置与删除、定时设置页、颜色/场景模式、自动播放创建/添加/开关/删除、网络异常页、趣味灯光/音乐要点。
- [x] 1.3 更新 `ui-execution` 技能加载态硬约束（含网络异常处理）。

## 2. 全量截图页

- [x] 2.1 `frames.ts` 新增 `buildChronologicalFrames`：按步骤序号、图片顺序展开全部截图，映射角色/子目标/意图/断言；动作图保留标注。
- [x] 2.2 `ReportFrames.vue` 改为按子目标分组、可折叠的全量时间序截图墙并显示截图总数；`FrameCard.vue` 显示步骤号；`FrameDetail.vue` 显示步骤/子目标/角色。
- [x] 2.3 扩充 `frontend/tests/report-generator/p0/frames.spec.ts`：验证全量顺序、动作图/纯截图/验收图、多图同步骤与原有标注逻辑。

## 3. 验证

- [x] 3.1 运行相关 pytest、frontend vitest、ruff、engines 风格/docstring 检查、`python -m run check` 和 `openspec validate --strict`。
