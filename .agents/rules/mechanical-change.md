# 大范围机械改造

一次改上百个文件之前按这个做。下面三条是 2026-11-24 全仓去注释里实际造成返工的做法。

- 动手前 `git fetch`，再看 `git log --oneline HEAD..origin/Kahoku`。基线过期时，rebase 会撞上百个冲突，剥离和门禁要全部重跑。
- 格式化只处理 `ruff format --check` 或对应检查报出的文件。不为每个文件起一次子进程。
- 批量读 git 对象用 `git cat-file --batch`。不为每个文件起一次 `git show`。

再加四条：

- 先确认会话有写 `.git`、`backend/apps`、归档目录的权限，再开始改。
- 正确性用逐文件 AST 对比兜底，不靠人眼看几百个 diff。语义不一致的文件跳过并单独处理。
- 先跑一次门禁摸底。改完只重跑受影响的项，最后再全量。
- `vitest` / `vite-build` 经 Python 子进程报 `EPERM` 时，用直接的 `npm test`、`npm run build` 和 CI 判断是不是这次改坏的。

Python 剥离注释时：`ast` 定位 docstring，`tokenize` 定位 `#`。保留 `# noqa`、`# type: ignore`、`# pragma`、`# fmt:`、shebang、编码声明。`silent-except` 只留 `# silent-except`。函数体删空后写 `pass`。

前端用解析器取注释区间，不用正则。`.vue` 按 script / style / template 分开处理。
