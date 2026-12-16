## ADDED Requirements

### Requirement: Govee Home 技能提供操作要点

系统 SHALL 在 `engines/backend_bridge/skills/platform/govee-home/SKILL.md` 提供 `govee-home` 平台技能，frontmatter MUST 含非空 `name: govee-home`、`description`，以及声明 `adb` 工具域「全部」预设的 `tools`。正文 MUST 至少覆盖以下经真机复核的操作要点：绿色相机快照浮层可用旁边箭头收起或展开，快照弹窗出现时应取消或返回关闭且不要在无弹窗时按返回退出详情页；详情页功能格同一时刻只有一个模式被选中并以蓝色填充，底部内容区随模式整体切换，看不到 DIY 列表时直接点 DIY 功能格切回而不是滑动寻找或重复点击；DIY 灯效保存后必须等待加载并确认详情页「我的DIY」列表出现新条目，未回到列表时不能交接；同一坐标连续点击无变化时应换入口或上报。

#### Scenario: 技能列出并声明工具

- **WHEN** 平台扫描技能根目录
- **THEN** 可用技能包含 `govee-home`
- **AND** 它属于 `platform` 类型并声明 `adb` 全部预设

#### Scenario: 正文覆盖快照浮层与模式面板

- **WHEN** 模型通过 `Skill` 查看器读取 `govee-home` 正文
- **THEN** 正文包含快照绿色浮层的收起/展开方式、模式选中蓝色填充与底部面板随模式切换的说明

#### Scenario: 正文覆盖 DIY 完成条件

- **WHEN** 模型读取 `govee-home` 正文
- **THEN** 正文写明保存后要等待加载并在「我的DIY」列表看到新条目才算完成
