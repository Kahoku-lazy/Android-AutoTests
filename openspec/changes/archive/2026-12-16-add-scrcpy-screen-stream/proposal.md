## Why

模型只在需要时拉取屏幕（典型场景是点击后确认页面），但现状每次都要新起 `adb shell input tap`（本机实测约 0.78s）和 `adb exec-out screencap -p`（简单页面约 0.44s、桌面壁纸约 3.6s），还要在平台侧做一次 PIL 缩放与 PNG 重编码（约 0.4s）。本机 10 轮真机对比已验证：改用常驻 scrcpy 视频流 + 控制通道后，点击后能拿到正确新画面的时间可从约 1.28s 降到约 0.18s（等画面稳定则约 0.33s），普通读缓存帧约 3~5ms，因此需要把这套方案正式接入平台。

## What Changes

- 在 `engines/ae_harness/tools/adb/` 下新增按 serial 管理的常驻会话模块（不跨层依赖 `engines/device`）：推送并启动固定版本的 scrcpy-server v5.1，建立 video + control 双 socket，用 PyAV 解码 H.264 视频流并只保留最新帧；随仓库携带 `scrcpy-server-v5.1.jar`，`requirements.txt` 新增 PyAV 依赖。
- 新增进程级会话注册表：首次使用设备时后台预热，任务开始/空闲/设备断开/进程退出时停流清理；流不可用或异常时自动回退现有 adb 实现，不改变模型可见的工具名、入参与返回结构。
- AI 设备的 `adb_screenshot` 在流可用时直接返回会话缓存帧（模型图长边 1024、JPEG q85 + base64），去掉每次截图的 PNG 重编码；`adb_screenshot_grid` 与带 `marks` 的截图改为在缓存帧上绘制，不再走原始 PNG 截图链路。
- `adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key` 优先经 scrcpy 控制通道注入事件，坐标按当前视频帧尺寸换算，失败自动回退 adb 命令；`input_text` 中文输入继续走现有 ADB 输入法。
- 会话记录动作完成时刻与画面变化；动作后的截图等待“内容变化并稳定”的新帧（带超时与 `settled` 标记），避免返回点击前的重复旧帧。
- 模型可见的工具契约保持现有名称与返回结构，仅普通截图的图片媒体类型改为 `image/jpeg`（带标注分支可继续使用现有标注格式）；需同步更新工具说明与相关测试。

## 关联文档

无关联 PRD 编号：本变更来源于开发者对截屏与点击延迟的真机实测优化需求，仓库中无对应 PRD 文档。

## Capabilities

### New Capabilities
- `device-screen-stream`: 设备常驻屏幕流会话（启动/停止/回退、最新帧、动作控制通道、动作后新鲜帧语义、图片输出契约）。

### Modified Capabilities

## Impact

- 代码：新增 `engines/ae_harness/tools/adb/` 下的协议/服务/解码/会话与进程级注册表模块；修改 `engines/ae_harness/tools/adb/tools.py`（截图、网格标注、点击/滑动/长按/按键路径）；可能补充 `engines/backend_bridge/session.py` 的预热调用。
- 依赖与资源：`requirements.txt` 新增 `av`（PyAV）；新增 734KB 的 `scrcpy-server-v5.1.jar` 及其 Apache-2.0 许可说明。
- 测试：新增协议编解码、会话状态机、新鲜帧等待、回退路径的单测；既有截图/工具测试需按 JPEG 媒体类型与流路径调整；真机对比验证 10 轮。
- 不在本变更范围：`engines/device/action.py` / `android_device.py` 的 `AdbControl`、`utils/live_screen.py` 的接入（按 `.agents/rules/engines/module-rules/device.md`，`ae_harness` 不 import `engines.device`）；`FLAG_SECURE` 页面黑屏仍由系统限制。
- 已知存量偏差：`openspec/specs/ai-device-action` 中关于 `screenshot_page` / `keep_local` / 原始 PNG 的截图要求与当前代码（工具为 `adb_*`、无 `keep_local`）不一致，属于本变更前的文档滞后，不在本变更内修正。
