# GitHub 规则

仓库只有长期分支 `Kahoku`。所有改动走「功能分支 → 改完提交 → 推送 → PR → 合并进 `Kahoku`」，不直推主干。

## 流程

```bash
git switch Kahoku && git pull
git switch -c feat/<主题>
# 在功能分支上改动、验证、提交
git add <模块路径>
git commit -m "feat(<模块>): <改了什么>"
git push -u origin feat/<主题>
gh pr create --base Kahoku
# CI 绿后合并，本地同步：
git switch Kahoku && git pull && git branch -d feat/<主题>
```

- PR 是合并申请：先在自己的分支上提交完，再请求并入 `Kahoku`。PR 打开后要继续改，直接往同一分支追加提交并 push，PR 会自动更新。
- 一个主题只开一个 PR。同一模块的连续微调并进同一 PR；文档、笔记、纯文案随最近的代码 PR 一起提或攒批，不单独开。
- 合并条件：`ci-phase1.yml` 的 `python` 与 `frontend` 两个 job 都绿。来自 fork 的首次贡献 PR，需维护者在 Actions 页批准运行 CI。
- 不直推 `Kahoku`，不改写已推送历史，不对 `Kahoku` 强推；要改就追加提交。

## 提交约定

- 一个提交只含一个模块的最终状态，不拆过程轮次。共享层（`frontend/src/shared/**`、`frontend/src/style.css`）与 `engines/**` 各单独提交，排在被消费模块之前。
- 提交信息 `{type}({scope}): {描述}`：type 取 `feat`/`fix`/`refactor`/`docs`/`test`/`chore`/`style`/`security`，scope 写模块名，描述写净变动；同时含 feat 与 fix 取主导类型。
- 只 `git add <模块路径>`，不用 `git add -A` / `git add .`；add 后重看该路径的 `git status`，确认没夹带未申报文件（归档、迁移、临时产物等）。

## 提交前验证

- 高风险改动（接口、模型/迁移、依赖、`engines/**`、共享层、跨模块）：先本地 `python -m run check` 全绿再提交；改后端还必须另跑受影响 pytest：`python -m pytest -c tests/pytest.ini tests/<模块> -q`（`run check` 不跑完整 pytest）。
- 低风险改动（单模块，不动接口、迁移、依赖）：只跑受影响门禁，全量留给 CI。
- 推送开 PR 后 CI 与本地验证并行；受影响门禁与 CI 都绿再合并。

GitHub 直连失败时，给这一条命令临时带代理：`git -c http.proxy=http://127.0.0.1:7897 -c https.proxy=http://127.0.0.1:7897 push origin <分支>`；不要把代理写进 `~/.gitconfig`。
