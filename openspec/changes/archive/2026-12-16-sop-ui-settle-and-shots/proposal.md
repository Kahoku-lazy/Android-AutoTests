## Why

近期 33 次 H005F/H705F 全量执行和真机观察显示两类问题：

1. 点击开关、保存、删除后 App 常出现加载圈或「网络异常」页，模型在加载未结束时继续点击同一按钮，造成重复操作与无效轮次；现有动作工具执行完立即返回，没有给页面固定稳定时间。
2. 报告查看器的「截图」页不是全量截图：它按子目标/角色分组，只给“动作前一张截图”配帧，且验收每个角色块只出一帧；动作 `with_screen` 返回的截图、纯观察截图、连续加载截图等不会全部显示，顺序也不是模型真实执行顺序。

## What Changes

- UI 动作工具（`adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key`、`adb_input_text`）在动作成功后固定等待 1.5 秒再返回结果；带 `with_screen=true` 时先截取动作后画面，再等待 1.5 秒后返回。
- 完善 `govee-home` 技能：补充快照前置（需先点选具体灯效）、定时设置页停留、颜色/场景模式判断、自动播放创建/添加/开关/删除、灯效库加载等待以及网络异常页处理等实测业务要点。
- 报告查看器「截图」页改为按子目标分组的全量截图墙：读取 `steps[].images` 的每一张截图，按 `phases[]` 子目标顺序分段，段内按 `steps[].index` 从小到大、同一步内按图片顺序展示；每张图带步骤号、所属子目标与角色，动作步骤图片保留点位/滑动标注，验收截图保留断言。

## 关联文档

依据：33 次 H705F 全量执行报告（任务 432–464）、0032 快照任务 453–455 与 0034 自动播放任务 459–460/466 的执行/验收记录，以及 2026-12-16 真机工具耗时探测。

## Capabilities

### New Capabilities

- 无。

### Modified Capabilities

- `ai-device-action`: UI 动作固定 1.5 秒稳定延时。
- `report-document-viewer`: 截图页全量、按执行顺序展示截图。

## Impact

- 代码：`engines/ae_harness/tools/adb/tools.py`、`frontend/src/modules/report-generator/viewer/frames.ts`、`ReportFrames.vue`、`FrameCard.vue`、`FrameDetail.vue` 及对应 `frontend/tests/report-generator/p0/frames.spec.ts`。
- 技能：`engines/backend_bridge/skills/platform/govee-home/SKILL.md`、`ui-execution/SKILL.md`。
- 不改报告文档 schema 与截图存储；已有报告即可按新视图展示全部截图。
