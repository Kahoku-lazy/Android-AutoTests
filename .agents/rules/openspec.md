# OpenSpec

## 何时需要变更单

满足任一条件才开变更单：

- 同时开发多个功能（相关功能可合并进同一个变更单，不按功能各开一个）；
- 改动影响 **3 个及以上文件**（只数代码、配置与规格；测试与文档不计）。

以下情况直接改代码，不开变更单：

- 单文件修改；
- 同一模块内 ≤2 个文件的微调；
- 纯文案、样式、文档、规则改动。

不开变更单不等于不评估：动手前仍要写清要改的文件清单与影响面（见根 `AGENTS.md` 行为规范第 7 条），并把这份清单带进提交说明。

功能变更走四件产物，顺序固定：

```text
proposal → specs → design → tasks
```

- `proposal.md` 写为什么做、改什么、影响面。
- `specs/**/*.md` 写行为规格，关键字用 `SHALL` / `MUST`。没有行为变化时，在 proposal 写 `skip_specs: true`；不写这个标记，`openspec validate` 会拒绝没有 delta 的变更。
- `design.md` 写方案，`tasks.md` 写实现清单。
- 正文用中文。OpenSpec 的结构性标题与 `SHALL` / `MUST` 保持英文。

入口是 `.agents/skills/` 下的 OpenSpec 技能，不是仓库里的斜杠命令。`opsx propose` 这类只是技能触发短语。

```bash
openspec list --json
openspec status --change <name> --json
openspec validate <name>
```

当前变更看 `openspec list --json`，不靠文档里的旧清单。

## 路径

```text
openspec/changes/<change-id>/                          # 进行中
openspec/changes/archive/<YYYY-MM-DD>-<change-id>/     # 归档后
```

归档后路径带日期。引用历史变更写全路径；`openspec/changes/<name>` 只在变更进行中有效。

## 和别的规则

- 改红线、禁止事项、准入清单、依赖方向、钱与配额：先按根 `AGENTS.md` 提变更申请，获批后再开 OpenSpec。
- 纯风格修复、docstring 补齐、局部文档勘误，不开变更。
- 提交仍走 [`github.md`](github.md) 的验证分级：高风险改动先跑 `python -m run check`，低风险改动跑受影响门禁，全量以 CI 双 job 为准。
