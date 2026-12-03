## 1. 退役生成器

- [x] 1.1 删除 `utils/arch_hub.py` 与 `utils/arch_hub_render.py`，验证：`Test-Path` 两者为 False，且 `git grep -n "arch_hub\|arch_hub_render"` 在仓库内无命中（除本次变更单与 `ruff.toml` 待清理项）
- [x] 1.2 从 `ruff.toml` 的 `lint.per-file-ignores` 移除 `arch_hub`，验证：`ruff check utils/ ruff.toml 2>/dev/null || .\.venv\Scripts\ruff.exe check` 无因缺少该文件而报错；`git grep -n "arch_hub"` 仅剩 `openspec/changes/retire-arch-hub/`

## 2. 回归与收尾

- [x] 2.1 全量门禁：`.\.venv\Scripts\python.exe -m run check`，验证：阻塞项 31/31 通过、退出码 0
- [x] 2.2 确认无残留入口文档：`git grep -n "架构总览"` 在 `utils/`、`README.md`、`AGENTS.md` 无指向已删工具的说法，验证：命中项逐条人工确认为其它语义（如 archify 产出的图）
- [x] 2.3 提交 `refactor(utils): 退役 arch_hub 架构总览生成器`，验证：`git status --porcelain` 干净，仅含 2 个删除 + 1 行配置改动
- [x] 2.4 归档变更单：`openspec archive retire-arch-hub --yes`，验证：`openspec list --json` 中不再出现该变更，`openspec/changes/archive/` 下出现带日期的目录
