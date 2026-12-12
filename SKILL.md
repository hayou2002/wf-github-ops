---
name: wf-github-ops
description: "本地 Git 整理与 GitHub 上传,先走这条:盘点 → 定范围 → 体检 → 提交/同步 → 推送 → 回读,再收拾远端、README 与 Release。触发场景:整理本地 git、传 GitHub、首次建库、暂存/回滚/同步、清分支或 worktree、发 Release;正式 PR 发布交给 git-ship。不用于单纯改代码、只做代码审查。"
license: MIT
metadata:
  version: "0.0.3"
---

# 本地 Git 整理与 GitHub 上传

本机散落多个仓库时，先看清状态，再决定哪个是正本、哪些该传上去；日常同步、暂存、回滚、PR 合并后拉回也走同一套状态判断。要改结构、增减依赖，交给 wf-maker。
> 开工先跑 `py -3 scripts/check_deps.py --bootstrap`：齐全只回一行，缺项按提示装；之后不重复全量检查，真正缺依赖时跑 `--need 名字`。

## 什么时候用

整段按这里走的场景：本机仓库盘点；把本地项目第一次传上 GitHub；把积压的提交推上去；日常 fetch/pull、stash、撤回未推送或已推送的提交；远端仓库的描述、分支、worktree 与 Release 维护。单个明确改动可以只走底座 4–6。

不走的场景：单纯改代码、只做代码审查、只做部署平台配置。

## 先取舍，再动手

每趟开工先花一步决定这趟用哪些，不要全带上：

1. 判断这次属于哪条支线，还是只走底座。
2. 逐条看这条支线列出的技能：这次真的用得上吗。用不上的不读、不写进本次记录，也不为了走全流程硬凑。
3. 动手前用一句话告诉用户：这次用哪几个、哪几个不用、为什么。

判断不了就去读那个技能的说明，不要先全部读完再判断。常见的「不用」：目录已经很熟就不用 oil-explore；这次只改文档就不用门面技能；仓库还没到见人的阶段就不用 beautify-github-readme；顺手看一眼改动就够，也不用做成一页汇报。

这套流程是提醒，不是卡点；能用小的就不做大。

## 底座（默认全走，按支线裁剪）

| 步骤 | 做什么 | 按需挂的技能 |
| --- | --- | --- |
| 1 盘点 | 本机仓库、远端、分支、未提交、未推送、落后/分叉、stash、是不是 worktree | oil-explore |
| 2 定范围 | 哪个是正本、这次传什么、脱敏边界 | — |
| 3 体检 | 凭据、隐私、不该进版本库的文件、大文件 | — |
| 4 提交 | 分组提交、写清说明；未推送可撤回，已推送用 revert | oil-diff |
| 5 推送 | 默认直推 main；正式 PR 走 git-ship；档案仓走 worktree 通道 | — |
| 6 验证 | 远端真看到了什么；绑定了 CI/部署就看 Checks/Deployment | — |

支线写明各走哪几步；涉及推送或远端改动时，体检（步骤 3）与验证（步骤 6）不能省。

## 支线（选一条，或者都不选）

| 支线 | 什么时候走 | 额外用到 | 产出 |
| --- | --- | --- | --- |
| ① 备份上传 | 平时的改动要传上去（默认） | oil-diff | 远端已同步 |
| ② 首次建库或公开 | 第一次把项目放上 GitHub | oil-explore、beautify-github-readme、oil-tone | 一个能见人的仓库 |
| ③ 远端维护 | 只想收拾线上仓库 | oil-govern、beautify-github-readme、oil-tone；发 Release 走 gh CLI | 远端状态清单 |
| ④ 正式发布 | 走分支加 PR 再合并 | git-ship 接管提交与推送 | 合并进 main |

支线 ② 建库时，README 必须带一张 `assets/readme/hero.svg`；用 `beautify-github-readme` 先出 2–3 个方向小样，按项目自身特征选择，不套统一模板，用户确认后再嵌入。公开前跑一遍「公开自检」：真实密钥已换成 `.env.example`，调试输出、本机路径和测试账号已清，README 与 LICENSE 已就位。生产与验收按 C5–C7，完整流程见 [hero.md](references/hero.md)。

支线里列出的技能同样按「先取舍再动手」逐条过；这次用不上，就照样跳过。

## 日常同步与回滚

- 先 `git status -sb`，再用 `repo_scan.py inventory` 看未提交、未推送、落后、分叉和 stash；不要只看 `git push` 报不报错。
- 未推送的本地提交可以用 `reset` 撤回；已经推送的用 `revert` 生成反向提交，不在共享分支强推。
- 切分支前未完成的改动用 `stash`；云端合并 PR 后必须切回 `main` 并 `pull`，否则本地还是旧代码。
- worktree 不会复制 `.env` 和依赖，建好后要补齐；合并完及时 `git worktree remove`，再 `git fetch --prune`。
- 密钥一旦推上去，先轮换，再 `git rm --cached` 并补 `.gitignore`；历史改写和强推单独确认。

完整命令与判断见 [daily-git.md](references/daily-git.md)。

## 我的习惯与红线

见 [habits.md](references/habits.md)。先按「凭据不进库、破坏性操作先问」执行。

## 重点强调与约束

- C1 凭据与示例都不外泄：`.env`、token、私钥、凭据文件一律不提交；提交 `.env.example` 只放变量名和说明；hero、README、截图示例不出现真实姓名、私聊原文、本机路径。密钥一旦泄露，先轮换再清历史。
- C2 破坏性远端操作先确认：强推、覆盖历史、改可见性、删分支或标签，先说明影响与回滚；已推送的历史优先用 revert，不用强推解决。
- C3 推送/合并后必须回读：`push` 没报错不算完成，要看到远端提交、文件或 Release；绑定了 CI/部署就看 Checks/Deployment；PR 合并后本地 `main` 必须 `pull`。
- C4 先用 `gh`，失败再退回 API：远端动作优先 `scripts/gh_cli.py`；`gh` 没有对应命令或明确失败时，才用 `scripts/gh_api.py` 兜底。
- C5 hero 先定方向，再做透明圆角：先出 2–3 个方向小样，用户确认后再放进 `assets/readme/hero.svg`，不许用统一模板顶替；外层背景给 `rx`，所有装饰包进同一 `clipPath`，四角 alpha 必须为 0。先跑 `scripts/check_hero_svg.py`，再逐角看 alpha。
- C6 版本与 Release 同步：改 manifest、删入口、改功能必须 bump 版本；从干净主分支构建测试，先建草稿 Release，传附件并校验后再发布；最后更新版本检测，保留上一版回退路径；推送失败先确认代理可用再重试，不静默跳过。
- C7 hero 要能看清、少 AI 味：背景不能过暗或过亮，文字对比要够；用真实界面、输出或结构做主角；不用通用渐变、玻璃卡、粒子、3D 球这类套版；先看 900px 与 360px 预览。

完整字段与执行证据见 [constraints.md](references/constraints.md)。

## 小队边界

需要多 Agent 并行开发时交给 `wf-vibecode`（它按任务决定是否组队）；本流程不组队，避免推送与远端操作分散责任。普通备份上传直接办理。

## 依赖与环境

见 [environment.md](references/environment.md)，由 wf-maker 生成，列了六个按需技能的来源与安装方式。需要你本人定的口径写进 `references/habits.md`；没有就先问一次。

## 详细步骤

每步的命令、判据、失败处理，以及通用的脱敏边界，都在 [playbook.md](references/playbook.md) 里。

盘点和体检用工作流自带的 `scripts/repo_scan.py`：`inventory` 看本机仓库现状（含 worktree、嵌套仓库、落后/分叉与 stash），`audit` 查凭据文件、超大文件和内容里的密钥与个人目录；`audit` 退出码 1（命中）说明有凭据文件被跟踪或有超过 100 MB 的文件，必须先处理再提交；退出码 2（跑不动）说明目录还不是 git 仓库或路径不对。

远端那边的事——新建仓库、改描述与标签、发 Release、删分支与标签——优先用 `scripts/gh_cli.py` 调 `gh`；`gh` 没有对应命令或明确失败时，才退回 `scripts/gh_api.py`。两者都从凭据管理器取 token，只留在内存里，不进命令行或日志（命令见 playbook 的支线 2、3）。要调视觉效果、要用户亲自点确认，或两条路都被限流时，再开浏览器带着用户一起点。

## 文件治理

本工作流不规定仓库内部结构，但每个仓库要有固定去处：源码与配置留在仓库根或既有目录；说明、决策和开发日志进 `docs/`；过程材料进 `work/`；交付物进 `outputs/`；可重建临时件进 `_temp/`。提交前确认构建产物、`node_modules/`、日志和本机路径都被 `.gitignore` 排除。清理只动可重建文件，删远端内容必须先确认。

## 维护与治理

- 版本：同一维护批次收口 +0.0.1，用 `wf.py bump` 记一条 `history`；只是用它传代码、只读盘点或刷新依赖都不升版。
- 体检：每月 `audit`；每季度或每用 10 次跑 `usability`，重点看「推送后是否真的回读」和「凭据是否仍被拦住」。
- 回看：新增远端动作先判断该进 `gh_api.py` 还是 playbook，不在正文后面继续堆命令。
