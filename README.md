# wf-github-ops

> 当前版本 `0.0.5`

![wf-github-ops 工作流示意:本机仓库经体检后推送,再回读远端确认](assets/readme/hero.svg)

查清本地改动、提交、GitHub 默认分支、最新发布和安装副本之间的差异。它也是复杂项目的 Git 治理中枢，统一管理工作线、分支、工作树、提交、合并门禁和面向非专业用户的项目状态。只查状态时不会同步、推送或清理。

[批量盘点与 ZIP 自检](references/delivery.md) · [复杂项目治理](references/governance.md) · [日常操作](references/daily-git.md) · [合并门禁与项目汇报](references/governance.md)

## 它会做什么

按目标选步骤。提交、推送、合并和发 Release 分别以用户要求为准。

**支线(选一条)**:

| 支线 | 什么时候走 | 产出 |
| --- | --- | --- |
| 1 备份上传 | 明确要求上传 | 核对远端提交 |
| 2 首次建库或公开 | 第一次把项目放上 GitHub | 一个能见人的仓库 |
| 3 远端维护 | 只想收拾线上仓库 | 远端状态清单 |
| 4 正式发布 | 走分支加 PR 再合并 | 合并进 main |

## 红线

- 凭据不进库:`.env`、密钥、令牌一律排除,只提交 `.env.example`。
- 破坏性操作先问:删仓库、强推、清分支、改远端设置。
- 上传后回读目标提交、Checks 与部署状态。合并后按需同步本地。
- 已推送的历史优先 `revert`,不在共享分支强推;密钥泄露先轮换再清历史。

## 自带工具

```bash
py -3 scripts/repo_scan.py inventory <目录>   # 盘本机仓库:分支、未提交、未推送、落后/分叉、stash、worktree
py -3 scripts/repo_scan.py audit <目录>       # 体检:凭据文件、超大文件、内容里的密钥与本机路径
py -3 scripts/check_hero_svg.py <hero.svg>    # hero 圆角与裁切结构检查
```

`audit` 退出码 1（命中）说明有该拦的东西被跟踪了,先处理再提交;退出码 2（跑不动）就先 `git init`。

使用已授权的 `gh` 查询 GitHub。批量核对可运行 `py -3 scripts/release_check.py <仓库A> <仓库B> --github`。去掉 `--github` 即为离线盘点。

## 日常 Git

切换分支前保护未提交内容。共享历史优先用 revert，删除和改写前确认恢复办法。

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

## 许可

MIT
