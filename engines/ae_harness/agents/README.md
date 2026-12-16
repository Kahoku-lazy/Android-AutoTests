# engines/ae_harness/agents

单个聊天智能体的最简实现：一个 Agent = 一个模型 + 一段提示词。

## 链路

```text
调用方传入提示词正文与连接参数
  │
  ▼
models.py        build_model 统一入口：校验连接参数，按类型造模型
  │
  ▼
creator.py       build_agent_model 造模型 → create_agent 把模型与提示词组合成 Agent
```

| 文件 | 只做一件事 |
| --- | --- |
| `config.py` | `load_log_keywords` 按型号读日志关键词 |
| `models.py` | `ChatModel` 字段声明即校验；`build_model(spec)` 是唯一的创建入口（chat / embedding / tts / asr / realtime），`create_model` 只负责 chat |
| `creator.py` | `build_agent_model` 把连接参数交给 `build_model`；`create_agent` 只接收**模型实例**与提示词正文，返回 Agent 与密钥环境变量名 |
| `../middleware/` | `UsageMonitorMiddleware` 记录每次调用的 token 与输入模态，可选挂载 |
| `../tools/adb/` | adb 设备工具：设备查询、点击、滑动、长按、输入、按键、装卸载、息屏、解锁、截图、UI dump |

## 如何创建 Agent

```python
from engines.ae_harness.agents.creator import build_agent_model, create_agent

model = build_agent_model(
    provider="openai",
    api_key_env="OPENAI_API_KEY",
    model_name="deepseek-flash",
    base_url="https://test-llm.lanjingerp.com/v1",
    parameters={"temperature": 0.3},  # 可选，按官方 Parameters 校验
    model_config_id=12,  # 可选，观测表按它归因
)

bundle = create_agent(
    name="ui_executor",  # 智能体名字，出现在消息里
    system_prompt="你是 UI 执行者。",  # 平台运营配置传入的正文
    model=model,
    api_key_env="OPENAI_API_KEY",
)

agent = bundle.agent  # 挂工具、跑任务都从这里拿
print(bundle.api_key_env)  # OPENAI_API_KEY，供用量记账归组
```

### 返回值

`create_agent` 返回 `AgentBundle`，两段：

| 字段 | 内容 |
| --- | --- |
| `agent` | 装配好的智能体，工具包为空 |
| `api_key_env` | 本次使用的密钥环境变量名，只有名字、没有值 |

`api_key_env` 是「用了哪把密钥」的回执，不是角色能力——角色本身仍只有名称、模型、系统提示词三样。它由调用方与模型一起传入，用量记账按这个名字归组。

### 参数

`build_agent_model`：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `provider` | 是 | 厂商名：`deepseek` / `dashscope` / `openai` |
| `api_key_env` | 是 | 密钥环境变量名，必须与厂商成对 |
| `model_name` | 是 | 厂商正式模型名 |
| `base_url` | 是 | 基础地址；**空串会被拒绝**，地址由配置给出 |
| `stream` | 否 | 默认 `True` |
| `parameters` | 否 | 官方 `Parameters` 的字段，创建时校验 |
| `model_config_id` | 否 | 配置行 id，写进实例的 `platform_ref` 供观测归因 |

`create_agent`：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `name` | 是 | 智能体名字 |
| `system_prompt` | 是 | 系统提示词正文，由调用方传入 |
| `model` | 是 | 已创建的模型实例（`build_agent_model` 或 `build_model` 的产物） |
| `api_key_env` | 是 | 密钥环境变量名，随模型一起给出 |
| `observers` | 否 | 额外的中间件 |
| `skills_or_loaders` | 否 | 技能目录，交给 `Toolkit` |

工具不在参数里，创建后挂载，见下文「工具」。

### 提示词来源

系统提示词不在本目录维护。平台新建 Agent 时从运营配置读取正文，再传给 `create_agent`。

没有模型短名，也没有 `models.yaml`。换模型只改调用方传入的 `provider`、`api_key_env`、`model_name`、`base_url`。

## 跑一次回复

```python
import asyncio

from agentscope.message import UserMsg


async def main() -> None:
    result = await agent.reply([UserMsg(name="user", content="你好")])
    print(result.get_text_content())


asyncio.run(main())
```

本目录没有可运行的角色入口。要跑一轮，在 `backend_bridge` 用上面的参数装配。

## 增加模型

不改本目录。调用方传入一组新的连接参数即可，`provider` 与 `api_key_env` 必须对应：

| provider | api_key_env | base_url |
| --- | --- | --- |
| `deepseek` | `DEEPSEEK_API_KEY` | 必填，如 `https://api.deepseek.com` |
| `dashscope` | `DASHSCOPE_API_KEY` | 必填，按控制台给出的地址 |
| `openai` | `OPENAI_API_KEY` | 必填，如 `https://test-llm.lanjingerp.com/v1` |

`base_url` 不再有引擎默认值：空串直接报错，避免「以为连官方、实际连网关」。

## 工具

工具不属于角色三要素，`create_agent` 不接收工具。拿到智能体之后再挂：

```python
from engines.ae_harness.agents.creator import build_agent_model, create_agent
from engines.ae_harness.tools import build_adb_tools

model = build_agent_model(
    provider="openai",
    api_key_env="OPENAI_API_KEY",
    model_name="deepseek-flash",
    base_url="https://test-llm.lanjingerp.com/v1",
)
bundle = create_agent(
    "ui_executor",
    "你是 UI 执行者。",
    model=model,
    api_key_env="OPENAI_API_KEY",
)

for tool in build_adb_tools():
    await bundle.agent.toolkit.add_tool(tool)
```

`add_tool` 是 async，逐个加即可。验收角色改用 `build_adb_readonly_tools()`，只挂 5 个只读工具。

| 工具 | 作用 | 只读 |
| --- | --- | --- |
| `adb_devices` | 列出已连接设备（序列号、状态、型号） | 是 |
| `adb_screenshot` | 截屏，返回图片块让模型直接看图 | 是 |
| `adb_dump_ui` | 导出界面控件（文字、描述、边界、可点） | 是 |
| `adb_tap` | 按归一化坐标点击 | 否 |
| `adb_swipe` | 按归一化坐标从一点滑到另一点 | 否 |
| `adb_long_press` | 按归一化坐标长按 | 否 |
| `adb_input_text` | 输入文本（ASCII 直接键入，中文等经设备输入法） | 否 |
| `adb_press_key` | 按 home / back / power 等 | 否 |
| `adb_install` | 安装或覆盖安装 APK | 否 |
| `adb_uninstall` | 卸载应用 | 否 |
| `adb_app_start` | 按包名启动应用 | 否 |
| `adb_app_stop` | 按包名强制停止（杀进程） | 否 |
| `adb_app_state` | 查看应用在前台、后台还是未运行 | 是 |
| `adb_screen_off` | 熄屏 | 否 |
| `adb_unlock` | 唤醒并解除锁屏 | 否 |

每个函数也可单独调用，返回 JSON 文本：

```python
from engines.ae_harness.tools.adb import adb_devices, adb_tap

print(adb_devices())
print(adb_tap(0.5, 0.5))  # 屏幕中心
```

### 坐标

`adb_tap`、`adb_swipe`、`adb_long_press` 只收**归一化坐标**：左上角 `(0, 0)`，右下角 `(1, 1)`。

工具内部用 `adb shell wm size` 读分辨率，再换算成像素执行，返回里同时给出像素值便于核对：

```json
{"status": true, "nx": 0.5, "ny": 0.5, "x": 720, "y": 1520}
```

超出 0~1 直接返回失败，不会执行动作。

### 截图

`adb_screenshot` 返回的不是纯文本，而是 `ToolChunk`：

| 块 | 内容 |
| --- | --- |
| `TextBlock` | JSON 元信息：`timestamp`、`status`、`bytes`、`image`、`screen`、`media_type`、`fresh`、`settled`、`frame_age_ms`、`cost_ms` |
| `DataBlock` | JPEG 的 base64，`media_type=image/jpeg` |

模型因此能直接看到画面，可以在提示词里要求它「先截图再判断」。

不落盘：截图只在内存里编码返回，长边在 1024 以内（默认由 scrcpy 在设备端缩到 484×1024 左右，JPEG q85）。

`with_timing`（默认 `True`）控制是否在元信息里带 `cost_ms`，即本次取图与编码的总毫秒数。设备会话预热后，同帧读缓存通常为 1~5 ms；动作后立即取图会等待内容变化并稳定，实测约 300 ms（p95 约 330 ms）。流不可用时自动退回 adb 截图。设置环境变量 `AA_SCREEN_STREAM=0` 可强制回到 adb 截图。

### 点位核对

点击前先让工具把待点的位置画在图上：

```python
adb_screenshot(marks=[[0.92, 0.07]])
```

图里会出现红圈加序号，模型看图判断红圈是否落在目标上。这一步替代了「点完看页面有没有变化」的盲试，把点错的代价降到最低。

### 设备选择

所有工具都有 `serial` 参数。只连一台时留空自动选中；连多台时必须指定，否则返回错误并列出在线设备。

### adb 来源

优先使用项目内的 `tools/platform-tools/adb.exe`（当前 37.0.2）；该文件不存在时才退回 PATH 里的 `adb`。

```python
from engines.ae_harness.tools.adb import adb_binary

print(adb_binary())  # D:\...\tools\platform-tools\adb.exe
```

### 已知限制

- `adb_dump_ui` 依赖 `uiautomator dump`。部分设备（实测三星 Android 11）会以 137 退出且不生成文件，此时返回 `available: false` 并附当前焦点窗口，请改用 `adb_screenshot`。
- `adb_input_text` 对 ASCII 直接键入；含非 ASCII 时经 ADBKeyboard 提交并恢复原输入法。工具层不下载安装包：设备未装时返回失败并给出 `python -m utils.adb_keyboard install --serial <serial>`；平台在 SOP 任务开始前自动预装。APK 不入库（GPL-2.0），离线环境设 `ADB_KEYBOARD_APK`。少数 App 可能拒绝第三方输入法。
- 截图存到系统临时目录 `ae_harness_adb_shots/`，返回的是路径，模型看不到图。

## 注意事项

1. **默认不挂工具。** `create_agent` 的 `toolkit` 不传时，Agent 工具为空。
2. **工具可创建后追加。**

   ```python
   from agentscope.permission import PermissionBehavior, PermissionDecision
   from agentscope.tool import FunctionTool

   await agent.toolkit.add_tool(
       FunctionTool(
           fn,
           name="fn",
           description="说明",
           permission=PermissionDecision(
               behavior=PermissionBehavior.ALLOW,
               message="允许",
           ),
       )
   )
   ```

   `add_tool` 是 async；默认权限是询问，不给 `ALLOW` 会停下来等确认。
3. **提示词要与工具匹配。** 提示词由调用方传入；正文要求使用的工具必须已经挂上，否则模型会尝试调用不存在的工具。
4. **上下文会累积。** 同一个 Agent 连续 `reply` 共享上下文；要干净开始就重新 `create_agent`。
