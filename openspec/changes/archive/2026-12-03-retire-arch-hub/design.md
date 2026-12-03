## Context

`utils/arch_hub.py` 与 `utils/arch_hub_render.py` 是一对生成器与渲染器：`build` 读 `dev_docs/ARCH_PRD/arch-model/` 下人工声明的层/模块/图 JSON，混合代码实测统计，渲染成 `ARCH-架构总览.html` 并落一份 `arch-hub.data.json`。约束有三条：输入目录已被删除（工具无法运行）、产物所在目录已 gitignore、`AGENTS.md` 已把架构真值定到代码。动机见 `proposal.md - Why`。

## Goals / Non-Goals

**Goals:**

- 彻底移除这两个文件及其在 `ruff.toml` 的豁免项，工作区不留半套工具
- 保证删除后 `python -m run check` 仍 31/31 通过，无门禁引用悬空

**Non-Goals:**

- 不重建任何「架构总览」替代物；需要看结构时读代码与 `.agents/docs/glossary/`
- 不动 `utils/gen_arch_stats.py`（门禁 boundary 依赖，职责不同）
- 不动 `dev_docs` 的入库白名单规则

## Decisions

**决策 1：直接删除，不做「留壳报错」的过渡。**
备选是保留 `arch_hub.py` 并让它在缺输入时打印「已退役，请读代码」。否决理由：输入目录不会再出现，留壳只是多一份要维护的死代码，且会被下一个人误当成可用工具。

**决策 2：连渲染器一起删，不拆分复用。**
`arch_hub_render.py` 的 HTML 模板只服务这一个产物，仓库没有第二处引用；拆出「通用渲染能力」属于为假想需求付维护费。

**决策 3：同步删 `ruff.toml` 的 T201 豁免项。**
该豁免按文件名列举，文件删掉后条目会变成指向不存在文件的噪声；ruff 不会因此报错，但会让「哪些脚本允许 print」的清单失真。

**决策 4：不做归档、不迁到 `temps/`。**
`AGENTS.md` 规定临时产物放 `temps/`，但这是退役而非保管：历史版本在 git 里可查（`git show 12be4531:utils/arch_hub.py`），留副本反而制造「现行工具」的错觉。

## 模块防火墙自检

- 跨 App import：不涉及。改动只在 `utils/` 与 `ruff.toml`。
- 跨 App import service/runner/consumer/state_machine：不涉及。
- INSERT/UPDATE/DELETE 收敛到各 App 的 `api.py`：不涉及，无数据库写入。
- 前端不直连数据库、仪表盘不做写操作：不涉及，无前端改动。
- 新增跨模块依赖：无。删除后依赖面缩小。

## Risks / Trade-offs

- [有人仍在本地用 `python -m utils.arch_hub` 生成架构总览，删后命令失效] → 报错即 `ModuleNotFoundError`，信息明确；需要历史产物可从 git 取回旧提交，需要结构信息改用代码与术语表。
- [架构总览曾作为评审材料，删后评审无现成 HTML] → 该 HTML 本就不入库（`dev_docs` 已 gitignore），评审方拿到的从来不是仓库里的文件，无增量损失。
- [漏删某处引用导致门禁红] → `git grep -n "arch_hub"` 全仓复核到只剩 `ruff.toml` 一处，删除后 grep 应为空；以 `python -m run check` 31/31 作为放行条件。

## Migration Plan

1. 删两个文件 → 2. 清 `ruff.toml` 豁免项 → 3. `git grep arch_hub` 确认为空 → 4. `python -m run check` 全绿 → 5. 合入后归档变更单。
回退：`git revert` 单个提交即可恢复两文件与配置行，无数据迁移、无状态变更。
