# GitHub 提交

仓库只有长期分支 `Kahoku`。改动走 `feature 分支 → PR → 合并进 Kahoku`，不直推主干。

- PR 按主题打包，不按改动次数：一次会话、一个主题只开一个 PR。同一模块的连续微调（删列 → 拆列 → 改交互）合并进同一个 PR；文档、笔记、纯文案改动不单独开 PR，跟最近一次代码 PR 一起提，或攒成一批。禁止为一次微调单独开 PR。

- 按功能模块提交：一次提交只含一个模块的最终状态。模块内改过多少轮、被后一轮覆盖过多少，都不拆——提交的是净结果，不是过程。信息用 `{type}({scope}): {描述}`，type 取 `feat` / `fix` / `refactor` / `docs` / `test` / `chore` / `style` / `security`，scope 取模块名（`ai-assistant` / `ops-console` / `report-generator` / `task-list` …），描述写净变动；一个提交同时含 feat 与 fix 时取主导类型。
- 共享层（`frontend/src/shared/**`、`frontend/src/style.css`、`tokens`、`patterns`）、`engines/**`、`openspec/**` 各单独成一提交，排在被消费模块之前；一个模块的提交不得夹带另一模块的文件。
- 按路径 `git add <模块路径>`。不用 `git add -A`，也不用 `git add .`：添加后重读该路径的 `git status`，确认没夹带未申报文件（归档目录、迁移、临时产物）；`-A` 会让已删除的包复活。
- 交付前全量门禁至少由 CI 覆盖一次，本地按风险分级：
  - **高风险**（接口、模型或迁移、依赖、`engines/**`、共享层、跨模块）：本地先 `python -m run check` 全绿，再提交。
  - **低风险**（单模块、不改接口、不动迁移与依赖）：本地只跑受影响门禁（该模块的 `vitest`、`eslint`、`vue-tsc`、`prettier-ts` 与相关 style / 自研门禁），全量交给 CI。
  `run check` 的 34 条阻塞项与 `ci-phase1.yml` 两个 job 点名的门禁一一对应（告警项只在本地跑），所以 CI 双绿等价于全量阻塞项绿。阻塞项失败即退出码 1，不另跑全量回归。
- 验收只覆盖受影响面：只跑改动文件所在模块与其直接消费方的测试，以及这次真正动到的入口手工走查；不受影响的模块不跑、不点。全量回归由 CI 与发版前承担，不在每次改动里重复。
- 先推后验：提交后立即 `git push` 开 PR 让 CI 跑起来，本地受影响门禁与 CI 并行；两边都绿再合并，不等本地全量绿才推。
- PR 以 `ci-phase1.yml` 的 `python` 与 `frontend` 两个 job 都绿为合并条件。首次贡献者的 PR 需维护者在 Actions 页批准运行 CI。
- 不改写已推送的历史。要修正就追加提交，不对 `Kahoku` 使用 `--force`。

```bash
git add <模块路径>
git commit -m "feat(scope): ..."
git push origin <feature分支>
gh pr create --base Kahoku
# CI 与本地受影响门禁并行；两者都绿后合并
```

## 代理

`~/.gitconfig` 不写 `http.proxy` / `https.proxy`。代理没开时，这两个键会让所有 `push` / `fetch` 失败，看起来像仓库故障。

直连超时或多次中断时，只给这一条命令加代理，端口以本机软件为准：

```bash
git -c http.proxy=http://127.0.0.1:7897 -c https.proxy=http://127.0.0.1:7897 push origin <branch>
```

用完执行 `Remove-Item Env:HTTPS_PROXY`。发现全局配置已被写死时：

```bash
git config --global --unset http.proxy
git config --global --unset https.proxy
```
