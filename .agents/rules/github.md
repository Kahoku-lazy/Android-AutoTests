# GitHub 提交

仓库只有长期分支 `Kahoku`。改动走 `feature 分支 → PR → 合并进 Kahoku`，不直推主干。

- 一次提交只做一件事。信息用 `{type}({scope}): {描述}`，type 取 `feat` / `fix` / `refactor` / `docs` / `test` / `chore` / `style` / `security`。
- 逐文件 `git add`。不用 `git add -A`：它会把未申报的目录改动一并带入，已删除的包会因此复活。
- 提交前跑 `python -m run check`。阻塞项失败即退出码 1，不另跑全量回归。
- PR 以 `ci-phase1.yml` 的 `python` 与 `frontend` 两个 job 都绿为合并条件。首次贡献者的 PR 需维护者在 Actions 页批准运行 CI。
- 不改写已推送的历史。要修正就追加提交，不对 `Kahoku` 使用 `--force`。

```bash
python -m run check
git add <具体文件>
git commit -m "feat(scope): ..."
git push origin <feature分支>
gh pr create --base Kahoku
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
