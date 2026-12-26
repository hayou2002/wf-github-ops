---
name: wf-github-ops
description: "触发场景：Git 与 GitHub 的仓库盘点、版本核对、同步、提交、推送、回滚、分支与工作树治理、README、Release 和多仓库交付。只处理请求的范围。不用于普通代码开发、单纯审查或生产部署。"
license: MIT
metadata:
  version: "0.0.5"
---

# Git 与 GitHub 交付

这是项目 Git 治理的唯一执行入口。`wf-vibecode` 负责判断何时进入治理，`wf-agent-team` 负责把协作任务绑定到工作树，`wf-design` 负责设计交接信息。本工作流负责状态盘点、分支、工作树、提交、合并、推送、回滚和 Release。

按请求选择最短路径。查状态只读，提交止于本地，推送止于指定远端，发布 Release 与合并 PR 分开。完整链路已获授权就一次做完。未授权不顺带更新安装副本、部署、清理、改权限或发布。已有明确暂缓指令时只保留本地工作。

| 用户目标 | 执行与停止条件 |
| --- | --- |
| 看当前仓库 | `git status -sb`，需要时读差异。多目录用 `scripts/repo_scan.py inventory`。跟踪引用可能过期，不能当实时远端 |
| 批量查版本、安装差异 | [版本与交付](references/delivery.md) 中的 `release_check.py`，列出每个仓库的事实和缺口，到此为止 |
| 暂存、同步、回滚 | 按[日常操作](references/daily-git.md)选对应段落，保护用户修改。先辨认 index 暂存与 stash 收起工作区的区别 |
| 提交或推送 | 核对仓库根、目标分支、上游、既有暂存与本次文件。执行 `repo_scan.py audit`，人工复核待提交或待推送内容。仅处理授权范围，提交后核对差异，推送后回读目标 SHA |
| 首次建库、远端维护 | [操作手册](references/playbook.md) 对应支线。核实所有者、可见性、分支保护和外部影响 |
| 发 Release、更新首页 | [版本与交付](references/delivery.md) 按目标核对文档、标签、附件与回退。仅完整 PR 合并请求才交 `git-ship` |
| 多组件联动、长期分支、工作树冲突或回退风险 | 读[复杂项目治理](references/governance.md)，建立工作线状态并按合并门禁推进 |

## 执行边界

- 仅在实际遇到缺项时查[环境](references/environment.md)。专业方法按命中问题读取原版入口与相关前提、例外和验收。陌生大仓库按需 `oil-explore`，需要可视化差异才用 `oil-diff`。
- 凭据、隐私、调试数据和无关产物不入库。遇到未归属修改先隔离。禁止以强推、覆盖本地历史、自动 stash 或清工作树解决冲突。不可逆操作先说明影响与恢复办法，取得明确授权。
- 使用宿主已授权的 Git 与 `gh`。本地状态盘点、分支和工作树隔离可按治理协议自动执行。本地提交完成后必须回读并用用户语言汇报。push、PR、合并、删除、回滚、Release 和部署仍需独立授权。读写失败分开报告，远端写入结果不明先回读，不盲重试。CI、部署和安装各有独立证据。仅说明本次完成项与未验证项。
- 详见[授权与回读](references/constraints.md)、[复杂项目治理](references/governance.md)及[项目偏好](references/habits.md)。维护本工作流才走 `wf-maker`，业务仓库遵循自身版本规则。
