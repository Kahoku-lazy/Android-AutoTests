## Why

`utils/arch_hub.py` 是「人工声明架构 + 代码实测数字」的架构总览生成器：输入读 `dev_docs/ARCH_PRD/arch-model/{layers,modules}.json` 与 `diagrams/*.json`，输出写回同目录的 `ARCH-架构总览.html` 与 `arch-hub.data.json`。`dev_docs` 已收敛为需求方本地目录、只入库 `笔记/`，这批输入与产物在本次清理中全部删除，工具**当前直接跑不起来**；同时 `AGENTS.md` 已明确「架构问题以实际代码为准，`dev_docs` 下的 ARCH 文档只作参考」，该工具赖以成立的前提——人工声明层作为架构权威——不再成立。

## What Changes

- 删除 `utils/arch_hub.py`（462 行）
- 删除 `utils/arch_hub_render.py`（1014 行）
- 从 `ruff.toml` 的 `lint.per-file-ignores` 里移除 `arch_hub` 这一项（T201 豁免）
- 不再产出 `dev_docs/ARCH_PRD/ARCH-架构总览.html`、`dev_docs/ARCH_PRD/arch-hub.data.json`
- **保留** `utils/gen_arch_stats.py`：它被质量门禁的 boundary job 直接调用（`utils/check_gates.py:549`、`:562`），职责是代码统计与依赖边界校验，与架构总览无关

## 关联文档

无。纯工具退役，不涉及需求编号；`skip_specs: true`，无行为规格变化。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。本次是工具退役，产品行为、接口契约、门禁项均不变，故在 `.openspec.yaml` 设 `skip_specs: true`，不生成 delta spec。

## Impact

| 面 | 影响 |
|---|---|
| 代码 | 删除 `utils/arch_hub.py`、`utils/arch_hub_render.py`，共 1476 行 |
| 配置 | `ruff.toml` 的 `lint.per-file-ignores` 少一个路径 |
| 门禁 | 无。`python -m run check` 不调用该工具，`arch_hub` 只在 `ruff.toml` 出现过 |
| 前后端 / 引擎 | 无。`backend/`、`engines/`、`frontend/` 均无引用 |
| 文档产出 | 不再生成架构总览 HTML；受影响的人改为读代码与 `.agents/docs/glossary/` |
| 测试 | 无该工具的测试资产 |
