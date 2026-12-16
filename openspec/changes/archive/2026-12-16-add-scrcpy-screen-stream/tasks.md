## 1. 依赖与资源

- [x] 1.1 在 `requirements.txt` 的 Device Control 区段加入 `av>=19.1.0`，在项目虚拟环境安装后验证 `python -c "import av; print(av.__version__)"` 输出版本；确认 PyAV 不影响现有依赖解析。
- [x] 1.2 新建 `engines/ae_harness/tools/adb/scrcpy/`，放入 `scrcpy-server-v5.1.jar` 与 Apache-2.0 许可/来源说明；用 `sha256sum`（或 PowerShell `Get-FileHash`）核对 SHA256 为 `7adb82c9634e015df3b34d7eef44a2a0fde4cd2a5d302a886e438e47f15c1739`。

## 2. 流会话核心

- [x] 2.1 实现 `engines/ae_harness/tools/adb/scrcpy/protocol.py`：scrcpy v5.1 触摸 32 字节与按键 14 字节消息编码、动作/指针/压力常量；按项目测试规则在 `temps/scrcpy_bench/verify_impl.py` 中断言字节布局与大小端，验证脚本全部通过。
- [x] 2.2 实现 `server.py`：jar 推送、空闲端口选择、adb forward、app_process 启停、等待 `/proc/net/unix` 就绪、按 video→control 顺序建立双 socket、`TCP_NODELAY` 与停止清理；用伪造 adb/socket 的 `verify_impl.py` 验证连接顺序、启动失败清理（forward 被移除、子进程被终止），并跑 ruff 检查。
- [x] 2.3 实现 `decoder.py`：延迟导入 PyAV、后台解码线程、最新 BGR 帧（时间戳 + 序号 + Condition 通知）、解码异常与分辨率变化时重建上下文；用伪造帧序列验证只保留最新帧、通知等待者与尺寸变化重置。
- [x] 2.4 实现 `session.py`：单设备会话的动作锁、取最新帧、tap/长按/滑动/按键注入、坐标按当前视频帧尺寸换算、动作完成时刻记录；验证脚本覆盖“无动作直接返回”“动作后新帧”“尺寸不匹配不发事件”“控制通道失败回退 adb”。
- [x] 2.5 实现动作后新鲜帧状态机：丢弃动作前的帧与内容未变化的重复帧，按降采样灰度差异判定变化，变化后等约 120ms 稳定窗口，总超时约 1500ms 并返回 `fresh` / `settled` / `frame_age_ms`；验证脚本构造“旧帧重复→变化帧→稳定帧”“始终无变化超时”“普通读屏立即返回”三组序列并断言结果。
- [x] 2.6 实现 `screen_sessions.py`：按 serial 的进程级注册表（per-serial 锁、单流、空闲默认 300s 停流、`atexit` 清理、`AA_SCREEN_STREAM=0` 关闭开关）；验证脚本用可控时钟验证复用同会话、空闲回收、开关关闭时直接返回不可用。
- [x] 2.7 实现模型图编码：普通帧按需编码 JPEG q85 并缓存到帧序号，标注/网格在缓存帧上复用现有 `_annotate` 后编码 JPEG q90，长边不超过 1024；验证脚本验证 `media_type` 为 `image/jpeg`、base64 可解码、同帧重复获取不重复编码。

## 3. 工具接入

- [x] 3.1 重构 `engines/ae_harness/tools/adb/tools.py` 的 `_screenshot_with_points`：流可用时读会话缓存帧并直接返回图片块；流不可用时回退 adb 并把图片统一转成长边 ≤1024 的 JPEG；在既有 payload 上追加 `fresh`、`settled`、`frame_age_ms` 且保持既有字段兼容；更新 `adb_screenshot` / `adb_screenshot_grid` 的 docstring；验证脚本通过并真机跑无标注截图。
- [x] 3.2 接入带 `marks` 与 `adb_screenshot_grid` 的标注分支到会话帧，保持圆环/行列号/坐标字段契约不变；验证脚本通过，真机网格图已人工查看确认标注清晰（`temps/scrcpy_bench/stream_grid_sample.jpg`）。
- [x] 3.3 将 `adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key` 改为优先走会话控制通道、失败回退 adb；保持返回 JSON 结构、归一化坐标与按键语义不变；验证脚本覆盖成功/回退路径，并在真机验证点击、滑动、长按、返回键各一次（`temps/scrcpy_bench/device_checks.json`）。
- [x] 3.4 将 `adb_app_start(with_screen=true)` 的截图接入会话，在应用就绪完成后等待新于就绪时刻的帧；验证脚本 mock 会话验证调用与回退行为，并在真机验证返回首屏图（`device_checks.json` 的 `app_start_screen`）。
- [x] 3.5 在 `engines/backend_bridge/session.py` 打开/恢复会话时后台调用 `ae_harness.tools.adb` 公开门面的 `screen_warm(serial)`，不阻塞会话创建；验证流启动异常不影响会话打开，并确认只使用既有的 `backend_bridge → ae_harness` 依赖方向。
- [x] 3.6 在 `engines/backend_bridge/workflow/bound_sop.py` 的任务开始入口（`require_online` 校验后、构建角色前）后台调用 `screen_warm(clean)`，使任务清单链路在模型首轮思考期间完成流预热；保留工具侧 adb 兜底，运行 SOP 契约测试、adb 回退验证与质量门禁确认无回归。

## 4. 测试、真机验证与收尾

- [x] 4.1 在 `temps/scrcpy_bench/verify_impl.py` 补齐协议、会话、新鲜度、回退、生命周期验证（按 `tests/AGENTS.md` 禁止新增单元测试，验证脚本不进 CI）；运行受影响 pytest（`test_app_start_ready_contract.py`、`test_adb_keyboard_parity.py`）与 ruff 检查均通过。
- [x] 4.2 在 `temps/scrcpy_bench/bench_integrated.py` 做 10 轮“点击设置图标→立即取图并转模型图”真机对比并保存 `results_integrated.json`：现状点击+取图总耗时均值 1343.0ms，新路径 309.8ms（p95 328.0ms），新路径动作 30.8ms，缓存读屏均值 3.0ms；旋屏、滑动、长按、按键与断流/开关回退结果见 `verify_device.py` 生成的 `device_checks.json`。
- [x] 4.3 同步文档与说明：更新 `engines/ae_harness/agents/README.md` 的图片格式、延迟与回退说明，记录 `scrcpy/NOTICE.md` 的版本升级与回退方式；运行 `python -m utils.check_gates --only engines-agents-style`、docstring 检查与 `python -m run check` 确认无新增违规。
- [x] 4.4 验证清理：真机运行后确认无残留 scrcpy 进程、adb forward 与设备端 jar，关闭设备会话回到桌面；确认 `AA_SCREEN_STREAM=0` 时截图与动作回退到 adb 行为。
