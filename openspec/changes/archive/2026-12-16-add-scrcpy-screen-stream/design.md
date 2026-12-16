## Context

动机与实测数据见 `proposal.md - Why`。当前相关约束：

- AI 设备工具在 `engines/ae_harness/tools/adb/tools.py` 内直接调用 `run_adb` / `run_adb_bytes`；`resolve_serial` 与 `screen_size` 依赖 `lock_serial` 的上下文缓存。AI 任务在 Daphne 进程的后台线程里执行（`assistant_threads.queue_turn` → `run_turn`），工具与模型在同一进程内同步调用，没有 HTTP 往返。
- 工具结果以 `ToolChunk`（文本 JSON + base64 图片块）返回，平台事件记录跳过 DataBlock，不落盘图片；`backend_bridge/session.py` 在每轮 `run_turn` 期间用 `lock_serial` 锁定设备序列号。
- 目前每次截图走 `screencap -p` → PIL 缩放到长边 1024 → PNG 重编码 → base64；本机实测桌面壁纸场景单次 `adb_screenshot` 约 3.9~4.2s（其中 `screencap` 约 3.6s、`_render` 约 0.4s），设置页场景动作+截图约 1.2~1.3s。
- `temps/scrcpy_bench` 原型 10 轮真机验证：scrcpy v5.1 常驻流 + 控制通道下，点击发送约 31ms（含 30ms 保持），点击后内容变化约 173ms、等稳定后转模型图约 334ms，普通读缓存帧约 3~5ms；首帧可能是旧画面重复帧（scrcpy 以约 100ms 周期重复上一帧），必须按内容变化过滤。
- 模块规则（`.agents/rules/engines/module-rules/ae-harness.md` 与 `device.md`）：`ae_harness` 不 import `engines/device`、`backend_bridge`、`apps.*`、`django.*`；设备能力经 `ae_harness/tools/adb/` 暴露；`engines/` 禁止随意新增自定义异常类；全仓 Python 不写注释（工具函数 docstring 例外）。

## Goals / Non-Goals

**Goals:**
- 在 `engines/ae_harness/tools/adb/` 下提供按 serial 常驻的屏幕流 + 动作控制会话，供现有 16 个 adb 工具复用。
- 普通截图直接读缓存帧，模型图统一为长边 ≤1024 的 JPEG，去掉每次 PNG 重编码；点击类工具走控制通道并保持原语义。
- 动作后的截图能区分并丢弃旧帧重复，在超时内等到新画面/稳定画面，并输出 `fresh` / `settled` / `frame_age_ms` 元信息。
- 任何流失败都不改变模型可见契约，自动回退现有 adb 路径；会话可预热、可空闲回收、退出清理干净。

**Non-Goals:**
- 不接入 `engines/device/action.py` / `android_device.py` 的 `AdbControl` 与 `utils/live_screen.py`（受模块规则限制，后续如要统一需单独立项评估）。
- 不修改 scrcpy 文本注入与中文输入法路径；`input_text` 保持现有 ADB 输入法实现。
- 不做跨进程采集服务、不做多设备并发流上限以外的调度改造、不修复既有文档偏差（见 proposal 的已知存量偏差）。
- 不绕过 `FLAG_SECURE`；受保护页面返回黑屏属于系统限制。

## Decisions

### D1 会话模块放在 `engines/ae_harness/tools/adb/` 内

新增子包 `engines/ae_harness/tools/adb/scrcpy/`：

- `protocol.py`：固定 scrcpy-server v5.1 的触摸/按键消息编码与常量。
- `server.py`：jar 推送、`adb forward`、`app_process` 启停、video/control 双 socket 建立。
- `decoder.py`：PyAV 解码线程、最新帧缓存、条件通知。
- `session.py`：单设备会话，取帧、动作注入、新鲜度等待、图像编码。
- `engines/ae_harness/tools/adb/screen_sessions.py`：进程级注册表（按 serial 的锁、空闲计时、预热/停止/清理）。

理由：`ae_harness` 不能 import `engines/device`，且现有 adb 工具已在此域直接做设备 I/O；放在同域不需要修改任何模块依赖规则。备选「放 `engines/device` 再向上 import」违反 `ae-harness.md` / `device.md`，若采用必须先走依赖方向变更申请，本次不采用。

依赖导入约束：PyAV、PIL、cv2 都在函数/线程内延迟导入，模块导入阶段不触发；不新增自定义异常类，内部失败用标准异常或现有 `AdbError`，外层仍按现有 `_fail` 返回 JSON，不抛出未处理异常。

### D2 scrcpy-server v5.1 固定版本与启动顺序

- 随仓库携带 `engines/ae_harness/tools/adb/scrcpy/scrcpy-server-v5.1.jar`（734,514 字节，SHA256 `7adb82c9634e015df3b34d7eef44a2a0fde4cd2a5d302a886e438e47f15c1739`，Apache-2.0，附许可说明）；版本号常量与协议模块绑定，升级 server 必须回归协议与真机用例。
- 启动参数：`tunnel_forward=true audio=false control=true raw_stream=true max_size=1024 max_fps=30 video_bit_rate=8000000 video_codec=h264`。
- 启动流程：`adb push` 到 `/data/local/tmp/scrcpy-server.jar` → 选空闲本地端口并 `adb forward tcp:<port> localabstract:scrcpy` → 启动 `CLASSPATH=... app_process / com.genymobile.scrcpy.Server 5.1 <args>` → **轮询设备 `/proc/net/unix` 确认 `scrcpy` socket 就绪后再连接**（原型中直接立即连接会因竞态无帧）→ 先连 video socket 再连 control socket（顺序不能反，server 按此顺序 accept）→ 启动解码线程并等待首帧。
- 启用 control 后必须两条 socket 都连上 server 才出流；两 socket 都设 `TCP_NODELAY`。会话停止时关闭 socket、终止本地 adb 子进程、`adb forward --remove`；server 默认 `cleanup=true` 退出时删除设备端 jar。启动实测约 0.8~1.0s，只在会话预热/首次使用时付一次。

### D3 解码与最新帧缓存

- 解码线程用 `av.CodecContext.create("h264", "r")` 逐块 `parse` / `decode`，输出 BGR numpy 帧，记录宿主单调时钟时间戳与递增序号；共享状态用 `Condition` 保护，只保留最新一帧并唤醒等待者。
- 新帧到来时覆盖旧帧，内存固定；不写盘、不进事件载荷。
- 分辨率变化（旋屏/折叠）或解码异常时丢弃当前解码上下文与缓存帧并重建解码上下文；重建期间控制动作因当前帧尺寸未知而回退 adb，MUST NOT 用旧尺寸发送触摸事件。
- 设备端编码器开启重复上一帧（约 100ms），因此“有新帧”不等于“画面已变”，新鲜度判断不能只看序号/时间戳。

### D4 模型图统一走 JPEG，去掉 PNG 重编码

- 流帧长边由 `max_size=1024` 在设备端缩好，与现工具长边标准一致。
- 普通截图：对当前帧按需编码一次 JPEG（q85）并缓存为该帧序号的字节，工具直接 `base64` 后拼 `DataBlock`，`media_type=image/jpeg`；不再调用 `_render`，不 resize、不 PNG。
- 带 `marks` / `adb_screenshot_grid`：复用现有 `_annotate` 的圆环/行列号绘制逻辑（在缓存 BGR 帧转成的 PIL 图上绘制，不 resize），输出 JPEG q90（`image/jpeg`）；既有的标记形态、归一化坐标与返回字段不变。只在这一分支付出绘制成本。
- adb 回退路径也按同一图片契约输出长边 ≤1024 的 JPEG（解码 PNG → 缩放 → JPEG），避免流/非流两条路径的媒体类型不一致；回退路径仍保留完整 adb 能力。
- `_screenshot_with_points` 的 `payload` 在现有字段上追加 `fresh`、`settled`、`frame_age_ms`；`bytes`、`image`、`media_type` 等既有字段保留。工具 docstring 中 PNG 描述同步更新；测试中断言 PNG 媒体类型的用例按新契约调整。

### D5 动作控制通道与坐标

- 复用同会话的 control socket；协议按 v5.1 源码实现：
  - 触摸消息 32 字节：`type=2`、`action`、`pointer_id=-2`（generic finger）、`x`/`y`（int32）、当前视频宽高（u16）、`pressure=65535`、`actionButton=0`、`buttons=0`；
  - 按键消息 14 字节：`type=0`、`action`、`keycode`、`repeat=0`、`metaState=0`。
- 工具语义保持：`adb_tap`/`adb_long_press`/`adb_swipe` 的归一化坐标先换算到**当前视频帧宽高**（`round(nx * (width - 1))` 口径与现有 `_normalized_to_px` 一致）；`screen_width/height` 字段填当前视频帧尺寸（server 会拒绝尺寸不匹配的位置事件，由 server 按 PositionMapper 映射到设备真实分辨率）。tap 采用 DOWN→保持 30ms→UP（原型验证可用）；长按保持用户时长；滑动按 duration 插值发送 MOVE 后 UP；`press_key` 使用 keycode DOWN/UP，未支持按键回退 adb。
- 会话级动作锁串行化同一设备的控制消息；发送失败、session 未就绪或尺寸不匹配时回退现有 `run_adb(["shell","input",...])`，返回结构不变。
- `adb_input_text`、`adb_screen_off`、`adb_unlock` 等继续走 adb；`adb_app_start(with_screen=true)` 的截图改走流会话（等待条件见 D6）。

### D6 动作后新鲜帧语义

- 所有会产生设备副作用的工具（控制通道动作与回退 adb 动作）在动作完成时调用会话的 `note_action(timestamp)`；`adb_app_start(with_screen=true)` 在就绪等待结束后也记录动作完成时刻。
- 截图请求分两类：
  - 无待处理动作：直接返回缓存最新帧（`fresh=true`、`settled=true`，带 `frame_age_ms`）；
  - 有动作且尚未消费：先丢弃时间戳早于动作完成时刻的帧；再等待一帧**内容相对动作前参考帧发生变化**（用降采样灰度帧的像素差异判定，例如 64×128、差值阈值的组合；阈值用“输入一个字/开关切换”等小区域变化回归校准），随后继续等待约 120ms 稳定窗口（窗口内无显著变化即停），再出图。总等待超时默认约 1500ms。
- 超时/画面始终无变化：返回最新可用帧，元信息 `settled=false`，同时在提示字段中说明（沿用现有工具文本 JSON 扩展，不抛异常）；不会把动作前捕获的帧当作动作结果。
- `adb_app_start(with_screen=true)` 已等待前台 Activity 稳定（默认 1200ms），其截图等待新于就绪完成时刻的帧即可，不重复做内容变化等待，避免同一调用再叠 1.5s。
- 这样对应原型的实测语义：丢弃首个旧帧重复后，内容变化约 170ms，等稳定+出图约 330ms；模型自行推理后再调用截图时通常直接命中缓存约 3~5ms。

### D7 进程级注册表、预热与清理

- 注册表为模块级单例（工具所在 Daphne 进程内），按 serial 映射会话；每台设备同一时刻至多一条流，会话创建/停止由 per-serial 锁保护。
- 预热路径：`backend_bridge/session.py` 在打开/恢复 AI 会话时、`backend_bridge/workflow/bound_sop.py` 在任务清单的 SOP 任务开始（`require_online` 校验后、构建角色前）后台调用 `warm(serial)`（通过 `ae_harness.tools.adb` 公开门面，属于允许的 `backend_bridge → ae_harness` 方向），不阻塞会话打开或任务启动；工具首次使用时也会懒启动，首次截图若流未就绪直接走 adb 兜底，同时后台继续启动流。
- 空闲超时（默认 300 秒无工具访问）自动停流；设备断开、流进程退出、`atexit` 注册清理时关闭 socket/进程/forward 并等 server 清理设备端 jar；不常驻空闲设备。
- 预热失败只记录日志并静默回退，不影响工具行为；不引入新的后台常驻服务或 HTTP 接口。

### D8 开关与可回退

- 环境变量开关（如 `AA_SCREEN_STREAM=0`）可强制关闭流路径，只走现有 adb 实现；未设置时默认启用，首次若依赖缺失（PyAV、jar 不存在、adb 不支持）自动降级。该开关用于线上快速回退与故障定位。

## 模块防火墙自检

- 新代码全部位于 `engines/ae_harness/tools/adb/`，不 import `apps.*`、`django.*`、`engines/backend_bridge` 或 `engines/device`；`engines/device` 不反向依赖任何新增代码。
- `backend_bridge/session.py` 只新增对 `engines/ae_harness.tools.adb` 门面的调用，符合既有 `backend_bridge → ae_harness` 依赖方向；不涉及其它 App。
- 不写数据库、不新增 HTTP/WebSocket 接口、不改前端；图片仍只通过 `ToolChunk` 返回。
- 不新增模块间依赖方向变更，不修改 AGENTS/规则；不新增自定义异常类；遵守引擎不写注释（工具 docstring 保留）。
- 既有偏差（`ai-device-action` 中 `screenshot_page`/`keep_local`/原始 PNG 的旧要求与当前代码不一致）记录在 proposal，不在本变更修改。

## Risks / Trade-offs

- [动作后首帧是旧画面重复] → 按内容变化 + 稳定窗口判断，并保留超时降级；单测覆盖“重复帧→变化帧→稳定帧”序列。
- [小范围 UI 变化（输入一个字、开关）被阈值漏判，导致等到超时] → 用像素变化比例/局部差异校准阈值，覆盖小变化回归用例；超时返回 `settled=false` 不阻塞流程。
- [PyAV 或 scrcpy jar 版本升级导致解码/协议不兼容] → 版本常量与 jar 哈希绑定，升级需跑真机回归；依赖缺失/启动失败自动回退 adb。
- [每个活跃设备多一个视频编码/解码进程，增加 CPU/电量] → 仅任务期间预热、300s 空闲停流、`max_size=1024`、`max_fps=30`（可按实测调低）；首帧启动约 1s 由预热摊薄。
- [旋转/折叠导致视频尺寸变化与解码器重建] → 尺寸变化时重建解码上下文并丢弃旧缓存，控制事件在尺寸未知时回退；真机覆盖旋屏用例。
- [首次调用恰逢流启动中] → 首次截图走 adb 兜底不额外等待，后台启动流，后续复用；预热在打开会话时提前触发。
- [多进程部署下每个进程各自建流] → 当前执行模型是 Daphne 单进程后台线程，进程内注册表可共享；若未来多进程，需独立变更改造为本地采集服务（本变更不作假设扩展）。
- [设备端 `FLAG_SECURE` 画面黑屏] → 属于 Android 安全限制，文档声明，不尝试绕过；截图仍返回合法图片。
- [用户期望总耗时同比例缩短] → 模型推理与视觉请求耗时不变，本变更只压缩工具执行段；验证时分别记录工具耗时与总耗时。

## Migration Plan

1. 新增依赖与资源：`requirements.txt` 加 `av>=19.1.0`，引入 jar 与许可文件，先只加模块与单测，不开流。
2. 接入截图链路：`_screenshot_with_points` 优先会话帧、回退 adb，统一 JPEG 契约，更新工具 docstring 与相关测试。
3. 接入动作链路：tap/swipe/long_press/press_key 优先控制通道，回退 adb；接入 `adb_app_start(with_screen=true)` 截图。
4. 接入预热与生命周期：`backend_bridge/session.py` 预热、注册表空闲清理、环境变量开关。
5. 真机回归与验收：10 轮点击后取图对比、普通截图缓存命中、滑动/长按/按键、旋屏、断流回退；跑受影响单测与 `python -m run check`。

回退策略：设置 `AA_SCREEN_STREAM=0` 即恢复纯 adb 路径；需要彻底回退时移除新模块、jar 与 `av` 依赖，工具行为回到当前实现，无数据库或前端回滚成本。
