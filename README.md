# wf-github-ops

> 当前版本：`0.0.3`（2026-12-12）

![wf-github-ops 工作流示意:本机仓库经体检后推送,再回读远端确认](assets/readme/hero.svg)

本地 Git 仓库的整理与上传工作流:先看清现场,再决定传什么,上传前体检,传完把远端也收拾干净。

给「只会用 GitHub 下载东西、存自己的东西」的人写的。命令都给全了,不需要先学 Git。

## 它会做什么

**底座(默认全走,按支线裁剪)**:盘点 → 定范围 → 体检 → 提交/同步 → 推送 → 验证

**支线(选一条)**:

| 支线 | 什么时候走 | 产出 |
| --- | --- | --- |
| 1 备份上传 | 平时的改动要传上去(默认) | 远端已同步 |
| 2 首次建库或公开 | 第一次把项目放上 GitHub | 一个能见人的仓库 |
| 3 远端维护 | 只想收拾线上仓库 | 远端状态清单 |
| 4 正式发布 | 走分支加 PR 再合并 | 合并进 main |

## 红线

- 凭据不进库:`.env`、密钥、令牌一律排除,只提交 `.env.example`。
- 破坏性操作先问:删仓库、强推、清分支、改远端设置。
- 传完要回读:远端真看到了什么,才算传完;绑定了 CI/部署就看 Checks/Deployment,PR 合并后本地 `main` 要 `pull`。
- 已推送的历史优先 `revert`,不在共享分支强推;密钥泄露先轮换再清历史。

## 自带工具

```bash
py -3 scripts/repo_scan.py inventory <目录>   # 盘本机仓库:分支、未提交、未推送、落后/分叉、stash、worktree
py -3 scripts/repo_scan.py audit <目录>       # 体检:凭据文件、超大文件、内容里的密钥与本机路径
py -3 scripts/check_hero_svg.py <hero.svg>    # hero 圆角与裁切结构检查
```

`audit` 退出码 1（命中）说明有该拦的东西被跟踪了,先处理再提交;退出码 2（跑不动）就先 `git init`。

远端的事不用开浏览器:新建仓库、改描述、发 Release 优先用 `scripts/gh_cli.py` 调 `gh`;`gh` 没有命令或明确失败时再退回 REST API,命令给全在 playbook 的支线里。

## 日常 Git

先看 `git status -sb` 和 `repo_scan.py inventory`；暂存用 `stash`，未推送的提交用 `reset`，已推送的用 `revert`；PR 合并后本地 `main` 必须 `pull`。完整命令与判断见 `references/daily-git.md`。

## README hero

新建仓库默认带 `assets/readme/hero.svg`。先出 2–3 个方向小样，用户确认后再做；
圆角用外层 `rx` + `clipPath` 裁住所有装饰，四角 alpha 必须为 0。
结构检查：`py -3 scripts/check_hero_svg.py assets/readme/hero.svg`。

## 安装

```bash
npx skills add hayou2002/wf-github-ops
```

## 依赖

按支线按需挂:`oil-explore`、`oil-diff`、`oil-govern`、`beautify-github-readme`、`oil-tone`、`git-ship`。不装也能走底座,只是少几个帮手。日常命令见 `references/daily-git.md`。

## 同系列

- [wf-maker](https://github.com/hayou2002/wf-maker):把流程做成工作流 Skill
- [wf-design](https://github.com/hayou2002/wf-design):网页、演示、图片、正式文件
- [wf-vibecode](https://github.com/hayou2002/wf-vibecode):日常 Vibe Coding
- [wf-hana-app](https://github.com/hayou2002/wf-hana-app):Hana 扩展应用开发
- [wf-dsh-plugin](https://github.com/hayou2002/wf-dsh-plugin):给 DeepSeek Harness 写插件

## 许可

MIT
