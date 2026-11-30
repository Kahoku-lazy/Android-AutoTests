# OpenSpec 规范驱动流程

> 本文是根 `AGENTS.md` 行为规范第 1 条（「遵循 OpenSpec 规范驱动流程」）的详解。
> git 分支 / 提交 / PR / 代理规则不在这里，见 [`github.md`](github.md)。

## 1. 入口：项目技能，不是斜杠命令

仓库**没有**定义 `/opsx:` 斜杠命令（`.github/` 下只有 `workflows/` 与 `ISSUE_TEMPLATE/`）；可用的入口是
`.agents/skills/` 下的 OpenSpec 技能：

| 阶段 | 技能 |
|---|---|
| 想清楚要不要做 | `openspec-explore` |
| 起草变更（一次出全部产物） | `openspec-propose` / `openspec-ff-change` |
| 建一个空变更 | `openspec-new-change` |
| 补下一件产物 | `openspec-continue-change` |
| 改已有变更的规划 | `openspec-update-change` |
| 实现 | `openspec-apply-change` |
| 验收 | `openspec-verify-change` |
| 归档 | `openspec-archive-change` / `openspec-bulk-archive-change` |
| 把 delta 合并回主规格 | `openspec-sync-specs` |

> 技能描述里的「opsx propose / opsx apply / opsx archive」是**触发别名短语**，不是本仓库定义的 `/opsx:` 斜杠命令。
> 具体能不能敲成 `/opsx:` 取决于宿主环境，仓库侧不做保证，不要再往文档里写斜杠形式。

底层是 `openspec` CLI（需已安装）。常用：

```bash
openspec list --json          # 当前变更与根目录（root.path 应为本仓库根）
openspec status --change <name> --json
openspec validate <name>
```

## 2. 四件产物（schema 定序）

`openspec/config.yaml` 指定 schema `android-autotests`，`openspec/schemas/android-autotests/schema.yaml`
把产物顺序写死为：

```text
proposal → specs → design → tasks
```

- `proposal.md`：为什么做、改什么、影响面（Capabilities 段是 proposal 与 specs 之间的契约）。
- `specs/**/*.md`：SHALL/MUST 行为规格（delta）。纯重构 / 工具链 / 文档类变更可用 `skip_specs: true` 显式跳过。
- `design.md`：技术方案。
- `tasks.md`：实现清单。

产物语言：`zh-CN`；OpenSpec 的结构性标题与 `SHALL` / `MUST` 关键字保持英文（`openspec/config.yaml` 的 `context` 段）。

## 3. 目录与归档命名

```text
openspec/
  config.yaml                         # schema + 语言约定
  schemas/android-autotests/          # 四件产物模板与指令
  specs/                              # 主规格（长期真相源）
  changes/<change-id>/                # 进行中的变更
  changes/archive/<YYYY-MM-DD>-<change-id>/   # 已归档
```

**归档后路径带日期前缀**。文档里引用历史变更时写全路径，例如
`openspec/changes/archive/2026-11-26-repo-wide-python-docstring`；
写 `openspec/changes/<name>` 只在变更进行中成立，归档后就指不到了。

查当前有哪些进行中的变更：`openspec list --json`，不要靠文档里的静态清单。

## 4. 与本仓库其它规则的关系

1. 变更涉及**红线 / 禁止事项 / 准入清单 / 依赖边界 / 钱与配额**时，先按根 `AGENTS.md` 第 4 条提「变更申请」，
   再开 OpenSpec 变更；变更申请本身不能代替需求方批准。
2. 纯风格修复、docstring 补齐、局部文档勘误**不必**开变更（见
   [`.agents/rules/engines-code-style.md`](../rules/engines-code-style.md) §7 第 4 条）。
3. 提交前仍要过 `python -m run check` 与 [`github.md`](github.md) 的 PR 流程。
