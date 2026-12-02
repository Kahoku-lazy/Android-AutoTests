# backend_bridge 技能目录

> 归属模块：`engines/backend_bridge/skills/` ｜ 类型：模块功能说明
> 上级约束：`engines/AGENTS.md` ｜ 技能协议：AgentScope 2.0.12 `building-blocks/tool/skill`

## 定位

技能是「给模型的说明书」，不是可调用工具。平台把「说明书 + 声明要用的工具」打成一个技能包：勾一个技能，模型就看到技能名与描述，需要时经内置 `Skill` 查看器读 `SKILL.md`，再用随技能挂上的工具执行。

技能只在 `backend_bridge`，不进 `ae_harness`：`ae_harness` 是原语层，不维护平台技能内容；`engines/agents/` 已退役，不要重建。

## 目录与三类

```text
engines/backend_bridge/skills/
├── platform/    平台技能：任何会话可用，内容与本平台强绑定
├── admin/       管理员专属：仅管理员发起的会话注册
└── general/     通用技能：与平台无关的工作法
```

- 每个技能是 `<类型>/<技能名>/SKILL.md`；技能名 kebab-case，全局唯一。
- 类型只由父目录决定，`SKILL.md` 不参与类型判定。
- 同名按「平台 → 管理员 → 通用」顺序保留第一个，并记一条带路径的告警。
- 每个类型目录的 `README.md` 写准入规则；根 `README.md` 写模板与协议。

## SKILL.md 契约

frontmatter：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `name` | 是 | kebab-case，全局唯一 |
| `description` | 是 | 一句话适用场景，会进模型提示词 |
| `tools` | 否 | 技能需要的工具域：`[{domain, preset}]`，`preset` 取 `all` / `readonly` |

`tools` 是平台扩展字段，AgentScope 的加载器只读 `name` / `description`，未知键被忽略；平台注册表自己解析它。

正文只写「什么时候用、按什么顺序用、失败怎么回」，不要假装技能能直接调工具。

## 注册与装配

1. `engines/backend_bridge/skills/registry.py` 扫描三类目录，解析 frontmatter 与 `tools`，校验声明的域与预设存在，返回 `SkillSpec`。
2. `engines/backend_bridge/agents/card_agent.py` 按助手 `skills` 名单与 `is_admin` 过滤，把选中技能目录传给 `create_agent(skills_or_loaders=...)`。
3. `engines/ae_harness/agents/creator.py` 构造 `Toolkit(skills_or_loaders=...)` 并交给 `Agent`；`Agent` 自动在提示词里列出技能并注册 `Skill` 查看器。
4. 装配顺序固定「先技能、后工具」：工具由 `skill_tools.build_skill_tools` 按 `tools` 声明挂载，多个技能声明同一域时按工具名去重。
5. `depends`：`device_pool` 由技能声明持有，不出现在助手「工具域」下拉；工具目录保持不变。

## 管理员门槛

- `admin/` 下的技能只在会话发起人是管理员时进入候选；管理员口径复用 `backend.shared.users.is_assistant_author`（超管或助手作者授权）。
- 判定在 backend 完成，`is_admin` 以布尔值传给 `card_agent`；engines 内不 import Django。
- 历史会话没有 `user_id` 时按非管理员处理，只少管理员技能，不中断对话。

## 失败隔离

缺 `SKILL.md`、frontmatter 缺 `name`/`description`、`tools` 声明了不存在的域或预设、读取异常，都只跳过该技能并记告警；其余技能照常注册，助手仍可装配。

## 新增一个技能

1. 在对应类型目录下建 `<技能名>/SKILL.md`，写 frontmatter（`name` / `description`，需要工具时写 `tools`）。
2. 正文按「适用场景 / 前置工具 / 步骤 / 规则」四段写，步骤要能照着执行。
3. 在类型目录的 `README.md` 表格里登记技能与配套工具域。
4. 验证：
   ```text
   python -c "from engines.backend_bridge.skills.registry import list_skills; print([s.name for s in list_skills(include_admin=True)])"
   python -m pytest -c tests/pytest.ini tests/ai_assistant/integration/test_skill_pack_assembly.py
   ```

## 相关路径

| 用途 | 路径 |
| --- | --- |
| 技能资产 | `engines/backend_bridge/skills/**` |
| 扫描与校验 | `engines/backend_bridge/skills/registry.py` |
| 工具域映射 | `engines/backend_bridge/agents/skill_tools.py` |
| 技能装配 | `engines/backend_bridge/agents/card_agent.py`、`engines/ae_harness/agents/creator.py` |
| 设备工具域 | `engines/ae_harness/tools/device_pool/` |
| 测试 | `tests/ai_assistant/integration/test_skill_pack_assembly.py` |
