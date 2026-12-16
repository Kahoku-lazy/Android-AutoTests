# ai-device-action Specification

## Purpose

定义 AI 智能体操作 Android 设备的行为契约：动作清单与坐标/方向语义、设备可用性与占用约束、动作后回传前台应用供跳转判定、包名发现、动作发出时刻留痕，以及设备动作执行归属（引擎侧自带工具 + 登记清单，平台侧保持现状）。

## Requirements

### Requirement: 智能体可执行设备 UI 动作

系统 SHALL 使 AI 智能体可对指定设备执行 `start_app / stop_app / click / long_click / swipe / back / input_text` 之一，并 SHALL 保留只读的 `current`（不产生设备副作用，仅读取前台应用）。`click`/`long_click` MUST 使用设备像素坐标，`swipe` MUST 使用方向与距离，`back` MUST 触发系统返回键。这些写动作 SHALL 由引擎侧设备工具经系统中转层直接执行；平台侧同名工具在本变更中 SHALL 保持现状不变（继续服务外部工具通道与工具箱调试页），引擎装配时 MUST 跳过注入清单里的同名设备动作工具，使同一动作在模型可见的工具集里只有一份。工具名、入参、返回形状与前端可见行为 MUST NOT 变化。

#### Scenario: 启动被测 App

- **WHEN** 智能体对指定设备调用 `start_app` 并传入包名
- **THEN** 该 App 在该设备上被启动并进入前台

#### Scenario: 点击页面元素坐标

- **WHEN** 智能体对指定设备调用 `click` 并传入元素中心坐标
- **THEN** 设备在对应坐标执行点击

#### Scenario: 读取当前前台

- **WHEN** 智能体对指定设备调用 `current`
- **THEN** 返回该设备当前前台 `package` 与 `activity`，且不改变设备状态

#### Scenario: 写动作由引擎工具执行

- **WHEN** 引擎在没有平台注入实现的情况下执行任一写动作
- **THEN** 动作经系统中转层直接作用于目标设备，且模型可见的设备动作只有引擎自带的一份

### Requirement: 设备动作受可用性与占用约束

系统 SHALL 在执行任何设备动作前校验目标设备已注册；当设备被执行引擎占用时 SHALL 拒绝执行并返回错误，且不产生设备副作用。

#### Scenario: 设备未注册

- **WHEN** 智能体对未注册的 serial 调用设备动作
- **THEN** 返回"设备未注册"错误，不执行动作

#### Scenario: 设备被执行引擎占用

- **WHEN** 目标设备处于执行引擎占用（占用标识含执行前缀）
- **THEN** 返回"设备正被执行引擎占用"错误，不执行动作

### Requirement: 动作返回前台应用供跳转判定

系统 SHALL 在每次动作执行后返回目标设备当前前台 `package` 与 `activity`，使智能体能据此判断点击是否引发页面跳转。

#### Scenario: 点击后前台变化

- **WHEN** 智能体点击一个可跳转元素后读取返回的前台
- **THEN** 返回的前台 `package`/`activity` 与点击前不同，智能体据此判定发生了跳转

### Requirement: 智能体可发现设备已安装的 App 包名

系统 SHALL 保留一个平台侧只读工具，可按关键词查询设备已安装包名（供获取被测 App 包名后再启动该 App）。该工具 MUST NOT 装配进执行模型的工具子集——执行模型的工具子集只含引擎自带的设备动作工具；其调用入口 SHALL 为工具网关与工具箱调试页。

#### Scenario: 按关键词获取包名

- **WHEN** 经工具网关或工具箱调试页调用包名查询并传入关键词（如 `openai`）
- **THEN** 返回该设备已安装包名中包含该关键词的包名列表（如 `com.govee.home`）

#### Scenario: 执行模型不再装配该工具

- **WHEN** 检查设备执行链路的执行模型工具子集
- **THEN** 其中不含包名查询工具

### Requirement: 设备动作记录并回传发出时间

系统 SHALL 在每个产生设备副作用的动作工具执行时记录该动作的**发出时刻**，取值 MUST 为北京时间（UTC+8）且精确到毫秒；该时刻 MUST 随该工具结果一并返回，使编排层能把它与该步截图一起交给验收模型。读取类动作 MUST NOT 被记为动作发出时刻。

点击类动作（按归一化坐标点击、按像素坐标点击或长按）与拖动类动作 MUST 携带坐标核对帧标识 `token`，该 `token` MUST 来自本步一次已完成的坐标核对（视觉路径的 `mark_dot` 或 xpath 路径的 `xpath_action` 标记）。滑动类动作若提供了 `token`，同样 MUST 复用该帧的起终点进行滑动。`token` 有效时，该次动作 MUST 用该帧的标记点定位，MUST NOT 为定位重新截取设备屏幕；`token` 缺失、过期或不属于该设备时 MUST 返回可读 error 且 MUST NOT 产生任何手势，MUST NOT 悄悄退回新截图或新估算。拖动类动作的帧 MUST 含两个标记点（起点与终点），帧里只有一个点时 MUST 返回可读 error 并提示先核对轨迹。点击类与拖动类动作 MUST 同时返回动作后的页面图（base64 + media_type），使执行模型无需再单独截屏核对；调用方显式要求不出图时 MUST NOT 返回该图。回图 MUST NOT 改变发出时刻的取值与语义。

#### Scenario: 点击类动作返回发出时间

- **WHEN** 智能体带有效帧标识执行一次点击类动作
- **THEN** 该工具结果中包含本次动作的发出时刻，且为北京时间毫秒精度

#### Scenario: 未确认锚点的点击被拒绝

- **WHEN** 智能体调用点击类动作但没带 `token`
- **THEN** 返回可读 error 并提示先做坐标核对，设备上 MUST NOT 发生任何手势

#### Scenario: 帧标识失效时动作失败

- **WHEN** 点击类动作带上的 `token` 已过期或不属于该设备
- **THEN** 返回可读 error，设备上 MUST NOT 发生点击，MUST NOT 改用新截图定位

#### Scenario: 点击返回点击后的页面图

- **WHEN** 智能体带有效帧标识点击成功
- **THEN** 该工具结果同时含 `action_time`、实际像素坐标与一张点击后的页面图

#### Scenario: 拖动按帧内轨迹执行并回图

- **WHEN** 智能体带上含起点与终点两个标记点的 `token` 调用拖动类动作
- **THEN** 拖动从该帧起点划到终点，返回体含起点与终点像素坐标、`action_time` 与拖动后的页面图

#### Scenario: 单点帧不能拖动

- **WHEN** 拖动类动作带上的 `token` 只对应一个标记点
- **THEN** 返回可读 error 并提示先核对拖动轨迹，设备上 MUST NOT 发生手势

#### Scenario: 有效帧标识的点击不重新截屏

- **WHEN** 点击类动作带上核对刚签发的有效 `token`
- **THEN** 该次动作按该帧的标记点执行，且设备侧只发生一次手势，不额外截屏

#### Scenario: 读取类动作不产生发出时间

- **WHEN** 智能体调用只读动作（如读取当前前台应用）
- **THEN** 该调用不产生设备副作用，且不被记录为动作发出时刻

### Requirement: 设备工具带登记清单

引擎 SHALL 以一份登记清单描述设备动作工具：每项含名字、说明书（描述与参数表）、实现引用与元数据（是否只读、是否串行、是否设备动作）。该清单 MUST 为纯数据且不依赖任何 AI 框架，框架翻译发生在清单之外的单独一层。

#### Scenario: 登记清单是唯一真相源

- **WHEN** 引擎装配设备工具
- **THEN** 装配只依据登记清单的名字、说明书与实现引用，不在别处再写一份描述

#### Scenario: 清单不依赖框架

- **WHEN** 检查登记清单模块的依赖
- **THEN** 它只含纯数据与实现引用，不 import 任何 AI 框架

### Requirement: 平台侧设备工具在本变更中保持不变

平台侧既有的设备动作工具 SHALL 在本变更中保持现状：其实现、入参、返回形状、分类元数据与启停开关行为 MUST NOT 变化；引擎侧设备工具 MUST NOT 改变平台工具的调用结果。

#### Scenario: 平台工具行为不变

- **WHEN** 经外部工具通道或工具箱调试页调用平台侧设备工具
- **THEN** 其行为与本次变更前一致

#### Scenario: apps 目录零改动

- **WHEN** 审阅本变更的改动范围
- **THEN** `apps/` 下没有任何文件改动

### Requirement: 截图工具只编一次并同时给出模型图与本地图

截图工具 SHALL 取**原始帧**后只编码一次作为模型输入，且该编码 MUST 为**无损、不缩放**（原始帧原尺寸 → PNG → base64），MUST NOT 对给模型的图做有损压缩或降采样，也 MUST NOT 先落到有损格式再二次压缩。工具返回 SHALL 同时包含给模型的图片数据（base64 与媒体类型 `image/png`）与本地图片信息（相对路径与文件名）。本地图片 SHALL 以**毫秒**精度时间戳命名（`capture_YYYYmmdd_HHMMSS_mmm.jpg`），SHALL 保存为全分辨率，且扩展名 MUST 与真实格式一致。`keep_local` 为假时 MUST NOT 写本地文件，但仍 SHALL 把图片数据给模型。

#### Scenario: 一次编码

- **WHEN** 角色调用截图工具
- **THEN** 设备只被取一次原始帧；给模型的图片由该原始帧直接编码得到，MUST NOT 存在中间的重复压缩

#### Scenario: 同时返回 base64 与本地路径

- **WHEN** 截图成功且 `keep_local` 为真
- **THEN** 工具返回里既有给模型的图片数据，也有本地图片的相对路径与文件名

#### Scenario: 本地图毫秒命名且格式一致

- **WHEN** 截图落盘
- **THEN** 文件名为 `capture_YYYYmmdd_HHMMSS_mmm.jpg`（毫秒三位），内容为全分辨率 JPEG，扩展名与真实格式一致

#### Scenario: 模型图不超过档位

- **WHEN** 角色调用截图工具并拿到给模型的图片
- **THEN** 该图片为**无损格式（PNG）**，且尺寸与原始帧一致（不缩放、不有损压缩）

#### Scenario: 不落盘时仍给模型

- **WHEN** `keep_local` 为假
- **THEN** 不写本地文件，本地路径与文件名如实为空，但给模型的图片数据仍 SHALL 返回

### Requirement: xpath 读取文本时列出全部命中

当 `xpath_action` 的动作为读取文本时，系统 SHALL 返回该 xpath 命中的全部元素。每条命中 MUST 带有与点击、长按相同的下标、元素文本，以及屏幕像素范围。返回中的 `text` SHALL 为入参 `index` 所指向那一条的文本；`index` 超出命中范围或没有任何命中时，`text` MUST 为空字符串。`count` MUST 等于命中条数。存在检查、点击与长按的行为 MUST NOT 因本要求而改变。

#### Scenario: 多个相同文本都带下标和范围

- **WHEN** 页面上有两个文本都是 `ON` 的元素命中同一 xpath，并以 `index` 为 0 读取文本
- **THEN** 返回的 `count` 为 2，`text` 为 `ON`，`items` 含下标 0 与 1，且每条都有该元素的像素范围

#### Scenario: 指定下标决定 text

- **WHEN** 同一 xpath 命中至少两条，并以 `index` 为 1 读取文本
- **THEN** `text` 为下标 1 那一条的文本，`items` 仍列出全部命中及其下标

#### Scenario: 没有命中

- **WHEN** 该 xpath 没有命中任何元素
- **THEN** 返回 `count` 为 0，`text` 为空字符串，`items` 为空列表

### Requirement: xpath 命中点可标记、可按序号点击

`xpath_action` SHALL 支持标记命中点：给出 `confirm`（默认开启）时，工具 MUST 截取当前屏幕，把**全部命中点画在同一张图上**，每个点带可读序号（从 1 开始，先按纵坐标升序、同纵坐标再按横坐标升序），并返回 `items[]`（序号、节点文本、像素 `x` / `y`）与该帧 `token`。图上序号 MUST 与 `items[]` 一一对应。命中 0 个时 MUST NOT 出图、MUST NOT 截屏。

点击类动作 SHALL 接受 `index`：给出时 MUST 点击该帧序号等于 `index` 的点；越界或该帧无此序号时 MUST 返回可读 error 且 MUST NOT 产生手势。

#### Scenario: 单命中直接给出标记图与帧标识

- **WHEN** 某次 xpath 候选只命中 1 个节点
- **THEN** 返回体含标记图、`token`、该节点的文本与像素坐标，图上该点带序号 1

#### Scenario: 多命中全部标在同一张图上

- **WHEN** 查询 `//*[@text='定时']` 命中 2 个节点，坐标分别为 (142, 774) 与 (230, 1684)
- **THEN** 返回一张同时带序号 1、2 两个标记的图，`items` 按纵坐标升序给出这两组序号与坐标

#### Scenario: 按序号点击命中的那一个

- **WHEN** 执行模型带 `token` 与 `index=2` 调用点击类动作
- **THEN** 点击落在该帧序号 2 的像素坐标上，并回传实际点击坐标

#### Scenario: 序号越界被拒绝

- **WHEN** 该帧只有 2 个标记点，点击时传 `index=5`
- **THEN** 返回可读 error，设备上 MUST NOT 发生手势

#### Scenario: 没命中就不出图

- **WHEN** 所有候选都未命中任何节点
- **THEN** 返回 `count=0`、不含标记图，MUST NOT 为本次查询截屏

### Requirement: xpath 文本匹配容忍写法差异

`xpath_action` 的文本匹配 MUST 先按原文精确匹配；未命中时 MUST 去掉空白、全角转半角、忽略大小写再匹配一次。工具 MUST 接受最多 3 个候选表达式，并在**一次 UI 树读取**内全部试完，MUST NOT 为每个候选各读一次 UI 树；结果 MUST 分别给出每个候选的命中数。

#### Scenario: 归一化匹配命中带空格的文案

- **WHEN** 页面上节点文本为 `睡 眠`，候选写的是 `睡眠`
- **THEN** 归一化匹配命中该节点，返回它的文本与像素坐标

#### Scenario: 多候选只读一次 UI 树

- **WHEN** 一次给出 3 个候选表达式
- **THEN** 工具只读一次 UI 树就把全部候选试完，并在结果里分别给出每个候选的命中数

### Requirement: 设备工具结果带本次耗时并省略冗余

每个 adb 设备工具返回结果 MUST 保留 `timestamp` 并附带本次调用的 `cost_ms`。结果 MUST NOT 再携带 `serial`、`bytes`、`original_bytes`、`media_type`、`image` 这些决策不需要的元数据；图片块本身、`screen` 原始分辨率、`marks` 候选点、`fresh`/`settled`/`frame_age_ms` 等影响判断的字段与错误信息 MUST 保留。工具名、入参与图片块位置 MUST 保持不变，包装失败 MUST NOT 改变动作是否已经执行的结果。

#### Scenario: 动作结果带耗时

- **WHEN** 模型调用任一 adb 设备工具
- **THEN** 返回结果同时含 `timestamp` 与本次调用耗时 `cost_ms`

#### Scenario: 截图结果保留关键字段

- **WHEN** 调用 `adb_screenshot` 或 `adb_screenshot_grid`
- **THEN** 结果仍含图片块、`screen`、`marks`（网格时）与新鲜度字段
- **AND** 结果不再含 `serial`、`bytes`、`original_bytes`、`media_type`、`image`

### Requirement: 重复坐标操作给出提示

同一任务/会话内，以相同工具和相同归一化坐标重复执行动作时，工具结果 MUST 附带重复次数 `repeat_count`、包含该坐标与次数的 `warning`，以及近期重复动作的 `repeated_actions` 列表（每项含工具、坐标与次数）。记录 MUST 在锁定设备的任务/会话开始时重置，MUST NOT 把上一条任务的重复记录带到下一条任务。提示 MUST NOT 影响设备动作的执行。

#### Scenario: 同一坐标第二次点击

- **WHEN** 同一任务内对同一归一化坐标连续调用 `adb_tap` 两次
- **THEN** 第二次结果含 `repeat_count=2`、指向该坐标的警告与重复动作列表

#### Scenario: 新任务重置记录

- **WHEN** 新任务锁定设备开始运行
- **THEN** 上一条任务的重复坐标记录不再出现

### Requirement: 动作工具可选同时返回动作后截图

`adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key` MUST 支持可选布尔参数 `with_screen`（默认 false）。为 true 且动作成功时，结果 MUST 在原有动作元信息之外附带动作后的截图图片块；动作 MUST 只执行一次，截图 MUST 读取动作后的可见页面。为 false 时返回结构与既有 JSON 文本保持一致。

#### Scenario: 点击并直接拿新画面

- **WHEN** 模型调用 `adb_tap(nx, ny, with_screen=true)`
- **THEN** 设备只发生一次点击
- **AND** 结果同时含点击元信息与点击后的截图

#### Scenario: 默认行为不变

- **WHEN** 模型调用上述动作且不传 `with_screen`
- **THEN** 返回与变更前一致的 JSON 文本结构

### Requirement: 点阵候选点紧凑返回

`adb_screenshot_grid` 的返回元信息 MUST 用按行优先排列的四元组数组 `marks` 表示候选点，每项依次为 `[行号, 列号, nx, ny]`；MUST 保留 `grid` 元数据、`screen`、`fresh`/`settled`/`frame_age_ms`、耗时、时间戳与图片块。图片上的点阵标注、点的数量、顺序与坐标 MUST NOT 变化；工具名与入参 MUST NOT 变化。

#### Scenario: 3×3 点阵返回九个四元组

- **WHEN** 模型调用 `adb_screenshot_grid` 且 `size=3`
- **THEN** 元信息 `marks` 为长度 9 的数组，每项是 `[row, col, nx, ny]`
- **AND** 第 1 项行号与列号均为 1，第 9 项行号与列号均为 3

#### Scenario: 点阵图片与坐标保持一致

- **WHEN** 模型按某个四元组的 `nx`、`ny` 点击
- **THEN** 点击位置对应点阵图上该行该列圆环的中心

### Requirement: UI 动作后固定等待稳定时间

`adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key`、`adb_input_text` 在动作成功执行后 MUST 等待 1.5 秒再返回结果；带 `with_screen=true` 时 MUST 先截取动作后画面，再等待 1.5 秒后返回，以免错过短暂弹窗。只读工具和 `adb_app_start` 的既有就绪等待 MUST NOT 叠加该延时。等待 MUST 只发生在动作成功路径，失败结果仍立即返回；返回的 `timestamp` 与 `cost_ms` 语义保持不变。

#### Scenario: 点击后等待再返回

- **WHEN** 模型调用 `adb_tap` 且设备执行成功
- **THEN** 工具在动作后至少等待 1.5 秒才返回结果

#### Scenario: 等待后再取动作后截图

- **WHEN** 模型调用 `adb_swipe(..., with_screen=true)`
- **THEN** 工具先执行滑动并截取动作后画面，再等待 1.5 秒后返回

#### Scenario: 只读工具不增加延时

- **WHEN** 模型调用 `adb_screenshot` 或 `adb_dump_ui`
- **THEN** 工具不附加 1.5 秒等待
