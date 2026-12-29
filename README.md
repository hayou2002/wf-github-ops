# wf-github-ops

![wf-github-ops：小猫邮递局，分岔的轨道送出包裹，纸飞机带回回执](assets/readme/hero.webp)

**让 AI 助手帮你管理 Git 仓库、维护 GitHub 首页和发布安装包。**

想知道一项修改有没有上线？它能分别核对本地文件、已提交的代码、GitHub 默认分支、最新 Release 和实际安装副本，告诉你差异在哪里。部署状态需要单独验证。

[快速安装](#快速安装) · [使用示例](#使用示例) · [最新版下载](https://github.com/hayou2002/wf-github-ops/releases/latest)

## 能帮你做什么

| 任务 | 你会得到什么 |
| --- | --- |
| 仓库盘点 | 哪些文件改了、哪些提交尚未推送、哪些项目的安装版本落后 |
| 提交与同步 | 本次提交包含什么，推到了哪个分支，远端是否一致 |
| README 维护 | 面向新读者的项目介绍、安装入口、使用示例与文档导航 |
| 版本发布 | 对应指定提交的 Release、安装包以及附件校验结果 |
| 多人协作 | 各条工作线的负责人、依赖、合并顺序和回退方案 |

## 快速安装

```bash
npx skills add hayou2002/wf-github-ops --skill wf-github-ops
```

也可以从 [Releases](https://github.com/hayou2002/wf-github-ops/releases/latest) 下载安装包，解压后把 `wf-github-ops/` 导入助手的技能目录。

本地操作需要 Git。内置检查脚本使用 Python 3，建议 3.11 或以上。操作 GitHub 时使用已登录且具备相应仓库权限的 GitHub CLI（`gh`）。[查看可选工具](references/environment.md)

## 使用示例

在项目目录里打开助手，试着提出一个具体目标：

> 用 wf-github-ops 看看哪些修改还没有推送，只列清单。

> 帮我更新首页，让新用户知道这个工具能做什么、怎么安装。保留原来的头图，先给我看本地稿。

> 对比最新正式版和当前主分支，列出还没发版的功能，先不要创建 Release。

只查状态时不会改动仓库。提交、推送、合并、发布和部署分别按授权执行。删除、强推或改写共享历史前，会说明影响和恢复办法。

## 深入使用

[日常 Git 操作](references/daily-git.md) · [版本盘点与 ZIP 校验](references/delivery.md) · [多分支与工作树协作](references/governance.md) · [首页与配图](references/hero.md)

## 相关项目

[wf-maker](https://github.com/hayou2002/wf-maker) · [wf-design](https://github.com/hayou2002/wf-design) · [wf-vibecode](https://github.com/hayou2002/wf-vibecode) · [wf-hana-app](https://github.com/hayou2002/wf-hana-app)

[MIT 许可](LICENSE)
