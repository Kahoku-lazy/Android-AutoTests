# Git 同步检查指令

> 适用本仓库（长期分支 `Kahoku`），Windows PowerShell。
> 目标：一眼确认「本地有没有没推的提交、远程有没有没拉的、工作区是否干净」。

## 1. 一条命令看结论

```powershell
git fetch --prune; git status -sb; git rev-list --left-right --count origin/Kahoku...HEAD
```

同步且干净时输出：

```text
## Kahoku...origin/Kahoku
0	0
```

读法：

| 输出 | 含义 |
|---|---|
| `## Kahoku...origin/Kahoku` 后面没有 `[ahead N]` / `[behind N]` | 与远程同点 |
| `[ahead 3]` | 本地有 3 个提交没推 |
| `[behind 2]` | 远程有 2 个提交没拉 |
| `git rev-list` 的输出 `0	0` | 左=落后，右=领先 |

## 2. 完整检查块

```powershell
git fetch --prune                                        # 先同步远程信息，不改工作区
git status -sb                                           # 当前分支 + 领先/落后
git rev-list --left-right --count origin/Kahoku...HEAD   # 精确数字：落后 领先
git log --oneline origin/Kahoku..HEAD                    # 我有、远程没有（未推送）
git log --oneline HEAD..origin/Kahoku                    # 远程有、我没有（未拉取）
git stash list                                           # 暂存区
git worktree list                                        # 额外工作区
git branch -vv                                           # 本地分支全貌（含上游与领先落后）
git branch -r                                            # 本地记录的远程分支
```

全部为空 / 同点时的样子：

```text
## Kahoku...origin/Kahoku
0	0
（后面几段全部无输出）
D:/Github/Android-AutoTests  0ab82b57 [Kahoku]
* Kahoku 0ab82b57 [origin/Kahoku] <提交说明>
  origin/HEAD -> origin/Kahoku
  origin/Kahoku
```

## 3. 分项速查

| 想查什么 | 命令 | 怎么看 |
|---|---|---|
| 远程有没有新东西 | `git fetch --prune` | 无输出=成功；`- [deleted]` 表示远程分支被删 |
| 我在哪、差几个提交 | `git status -sb` | 首行 `## 分支...上游`，带 `[ahead/behind]` 即有差异 |
| 精确落后/领先 | `git rev-list --left-right --count origin/Kahoku...HEAD` | 输出两列：左=落后，右=领先 |
| 两个提交是否同一个 | `git rev-parse HEAD origin/Kahoku` | 两行哈希相同即完全同点 |
| 工作区干不干净 | `git status --porcelain` | 无输出=干净；`M` 改动、`??` 未跟踪 |
| 只看未跟踪文件 | `git ls-files --others --exclude-standard` | 无输出=没有漏提交的新文件 |
| 本地分支全貌 | `git branch -vv` | 行尾 `[上游: ahead/behind]` 最准 |
| 远程分支（本地记录） | `git branch -r` | 可能是旧快照，先 fetch |
| 远程分支（GitHub 真实） | `gh api repos/Kahoku-lazy/Android-AutoTests/branches --jq '.[].name'` | 排除本地缓存干扰 |
| 当前分支有没有未合入提交 | `git log --oneline origin/Kahoku..HEAD` | 空=全部已合入 |
| 本地分支内容是否等于远程 | `git diff --stat HEAD origin/Kahoku` | 无输出=内容一致 |

## 4. GitHub 侧（gh）

| 想查什么 | 命令 |
|---|---|
| 开放 PR | `gh pr list --state open` |
| 某个 PR 的可合并状态 | `gh pr view <号> --json state,mergeable,mergeStateStatus` |
| 某个 PR 的 CI | `gh pr checks <号>`（加 `--watch` 会等到结束） |
| 远程真实分支列表 | `gh api repos/Kahoku-lazy/Android-AutoTests/branches --jq '.[].name'` |

`mergeStateStatus` 读法：`CLEAN` 可合并；`BLOCKED` 在等必检项（`python` / `frontend` 两个 job）；`DIRTY` 有冲突。

## 5. 常见坑

1. **先 `git fetch`，否则 ahead/behind 是旧的。** `git status` 用的是上次 fetch 的远程快照，不 fetch 永远显示「同步」。
2. **PowerShell 里 git 的正常提示会显示成红字**（git 把提示写到 stderr）。判断成败看退出码，不要看颜色：
   ```powershell
   git fetch --prune; $LASTEXITCODE
   ```
3. **网络抖动**（`Recv failure: Connection was reset`）只需重试；重试后正常即可，不影响仓库。合并 PR 之后即使本地 `pull` 失败，也只需下次开工前补一次 `git pull --ff-only origin Kahoku`。
4. **`git branch -r` 是本地缓存**，删除远程分支后要 `git fetch --prune` 才会消失。

## 6. 收尾动作

```powershell
git fetch --prune                                   # 清掉远程已删分支的本地记录
git log --oneline origin/Kahoku..<分支名>            # 删分支前确认没有未合入提交
git branch -d <分支名>                               # 删本地分支（-d 会拒绝未合并的）
git push origin --delete <分支名>                     # 删远程分支（已合并后）
```
