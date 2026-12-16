# scrcpy-server 资源说明

- 资源：`scrcpy-server-v5.1.jar`
- 版本：scrcpy v5.1
- 来源：https://github.com/Genymobile/scrcpy/releases/download/v5.1/scrcpy-server-v5.1
- 许可证：Apache License 2.0，全文见同目录 `LICENSE-scrcpy.txt`
- SHA256：`7adb82c9634e015df3b34d7eef44a2a0fde4cd2a5d302a886e438e47f15c1739`

协议模块与版本强绑定；升级 server 必须先回归触摸、滑动、长按、按键与旋屏场景。

回退方式：设置环境变量 `AA_SCREEN_STREAM=0` 可禁用常驻流，全部截图与动作回退到 adb 实现；移除本目录依赖与 `requirements.txt` 中的 `av` 可彻底回退。
