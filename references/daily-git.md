# 日常 Git：同步、暂存、回滚与 PR 回读

先看状态，再选动作。所有破坏性操作先确认；已推送的历史优先用 `revert`，不改写共享分支。

## 1. 先看状态

```bash
git status -sb
# 需要实时状态时只读查询目标远端，fetch 会更新本地引用
py -3 scripts/repo_scan.py inventory <目录>
git log --oneline --decorate -10
```

判断四件事：有没有未提交、有没有未推送、有没有落后、有没有分叉和 stash。

| 状态 | 处理 |
| --- | --- |
| ahead > 0，behind = 0 | 正常推送 |
| ahead = 0，behind > 0 | `git pull --ff-only` |
| ahead > 0，behind > 0 | 已分叉：先 `fetch`，看两边提交，再决定 merge 或 rebase |
| 没有 upstream | `git push -u origin <branch>` 建跟踪关系 |
| stash > 0 | 先 `git stash list` 看清是什么，再决定 pop 还是保留 |

分叉时不要直接 `push --force`。先看 `git log --left-right --graph HEAD...@{u}`，确认远端多的是什么、本地多的是什么。

## 2. 暂存 stash

适合：改到一半、还不值得提交，但需要切分支处理别的事。

```bash
git stash push -u -m "wip: 正在改筛选"
git stash list
git stash pop          # 恢复并删除这条 stash
git stash apply        # 恢复但保留 stash
```

`-u` 会把未跟踪文件一起收起来；`.env` 这类文件本来就不该被跟踪，先确认 `.gitignore` 生效。恢复冲突时先解决冲突，确认工作区正常后再 `git stash drop`。

## 3. 撤回

### 还没推送

```bash
git reset --soft HEAD~1     # 撤回提交，改动留在暂存区
git reset --mixed HEAD~1    # 撤回提交，改动留在工作区
git reset --hard HEAD~1     # 连改动一起丢弃，先确认
git restore <file>          # 丢弃单个文件的未提交改动
git restore --staged <file> # 只把文件移出暂存区
```

`--hard` 会丢工作区内容，执行前必须确认没有要保留的改动。

### 已经推送

```bash
git revert <commit>
git push origin <branch>
```

`revert` 会生成一条反向提交，保留历史，适合共享分支和已经合并的提交。不要在 `main` 或别人正在用的分支上强推来“撤回”。

### 已经推送了密钥

1. 先去平台后台轮换/吊销旧密钥；把它当成已经泄露。
2. `git rm --cached .env`，确认本地文件还在。
3. 把 `.env` 写进 `.gitignore`，补一份只含变量名和说明的 `.env.example`。
4. 提交并推送这次移除。
5. 需要清理历史时先说明影响，得到明确同意后再改写；改写后所有协作者都要重新同步。

## 4. 同步与冲突

```bash
git pull --ff-only
git fetch origin
git log --left-right --graph HEAD...@{u}
```

能快进就快进；已经分叉时，先看两边提交再选 merge 或 rebase。解决冲突后跑关联测试，再推送。不要对别人正在使用的分支做 rebase。

PR 合并先核对远端目标提交。仅当需要同步、无本地冲突且已确认分支时使用 `git pull --ff-only`。清理合并分支需要独立授权。

## 5. PR 与合并

完整正式发布走 `git-ship`：它负责切分支、提交、推送、创建 PR、等检查、合并和回 `main`。只在用户明确要求完整发布时调用；只提 PR 不合并时不要用它。

手动 PR 的最小闭环：

```bash
git switch -c feat/<name>
git add <明确文件>
git commit -m "<做了什么 + 为什么>"
git push -u origin feat/<name>
gh pr create --fill
gh pr checks --watch
```

按授权在原分支追加修订。合并前核对 Checks，合并后回读状态。

## 6. Worktree

```bash
git worktree add ../<repo>-<feature> -b feat/<name>
git worktree list
# 清理另行确认，先核对工作树与恢复路径
```

新工作树按项目说明准备依赖，敏感配置遵循项目约定。合并后先检查独有文件和活跃占用，再决定是否清理。

## 7. 密钥、忽略清单与大文件

- 真实密钥放 `.env`，只提交 `.env.example`，里面写变量名、用途和占位值。
- `.env` 已经被跟踪时，加 `.gitignore` 不会自动让它消失；必须 `git rm --cached` 并提交。
- `repo_scan.py audit` 退出码 1 表示有凭据文件被跟踪，或有超过 100 MB 的已跟踪文件；先处理再提交。
- 超过 5 MB 的文件逐个确认；超过 50 MB 考虑 Git LFS 或外部存储；超过 100 MB GitHub 会直接拒绝。
- 构建产物、日志、缓存、依赖目录交给 `.gitignore`，不要靠提交后手动删。

## 8. CI 与部署联动

推送或合并后，如果仓库绑定了 CI、Vercel、Cloudflare 或其他托管平台：

```bash
gh pr checks <pr>
gh run list --limit 5
```

看 Checks 是否通过、Preview 是否生成、Production 是否更新。构建失败就把云端日志拉回本地，修好并在本地跑通构建后再推。`push` 成功不等于部署成功，`deploying` 也不等于已经上线。

## 9. Release 顺序

按[交付清单](delivery.md)验证确切候选提交，草稿附件通过后再按授权发布。

## 10. 常用命令速查

| 想做什么 | 命令 |
| --- | --- |
| 看当前状态 | `git status -sb` |
| 看未推送提交 | `git log --oneline @{u}..HEAD` |
| 暂存半成品 | `git stash push -u -m "wip"` |
| 撤回未推送提交 | `git reset --soft HEAD~1` |
| 撤回已推送提交 | `git revert <commit>` |
| 快进同步 | `git pull --ff-only` |
| 看分叉 | `git log --left-right --graph HEAD...@{u}` |
| 建 worktree | `git worktree add ../<repo>-<feature> -b feat/<name>` |
| 看 PR 检查 | `gh pr checks --watch` |
| 创建草稿 | `gh release create <tag> --target <SHA> --draft --notes-file <说明>` |
