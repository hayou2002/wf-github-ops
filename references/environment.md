# wf-github-ops 环境清单

> 由 wf-maker 生成，请勿手改；要改就改 `sources.json` 后重跑 `wf.py env`。

更新时间：2026-12-20

## 开工前自检

日常只查当前缺项。以下命令适用于带检查脚本的工作流，否则使用下方 Maker 命令。

- 安装自检（可选）：`py -3 scripts/check_deps.py --bootstrap`，按授权安装。
- 后续使用：不主动全量检查；某个步骤真正用到某依赖却发现没有时，跑 `py -3 scripts/check_deps.py --need 依赖名`。
- 只有 wf-maker 时，把上面的 `check_deps.py` 换成 `wf.py deps <工作流>`。
- 分享给其他人前跑一次 `deps --portable`，确保没有「来源缺失」。

## 技能依赖

| 技能 | 版本 | 关系 | 来源 | 安装方式 | 用途 |
| --- | --- | --- | --- | --- | --- |
| beautify-github-readme | dbd18b6070cc | 引用 | GitHub oil-oil/beautify-github-readme › skills/beautify-github-readme | npx --yes skills add oil-oil/beautify-github-readme --skill beautify-github-readme | 支线 ②③：仓库门面，重做首页 README 与配图 |
| git-ship | acd9900cc89d / 本机 1.1.0 | 引用 | GitHub oil-oil/git-ship | npx --yes skills add oil-oil/git-ship | 支线 ④：正式发布时接管提交与推送；会自动合并，仅用户明确要求时走 |
| oil-diff | 9137a80522ce / 本机 0.1.0 | 引用 | GitHub oil-oil/oil-diff | npx --yes skills add oil-oil/oil-diff | 底座步骤 3、4：提交前把改动做成网页，看清有没有夹带 |
| oil-explore | 0.6.0 | 引用 | GitHub oil-oil/oil-dev-skills › skills/oil-explore | npx --yes skills add oil-oil/oil-dev-skills --skill oil-explore | 底座步骤 1：只在遇到陌生大目录、要判断该不该整个传上去时用；支线 ② 摸清结构 |
| oil-govern | 0.8.0 | 引用 | GitHub oil-oil/oil-dev-skills › skills/oil-govern | npx --yes skills add oil-oil/oil-dev-skills --skill oil-govern | 支线 ③：远端维护时体检分支、worktree 与过期文档 |
| oil-tone | d40d7eaffcf6 | 引用 | GitHub oil-oil/oil-tone › skills/oil-tone | npx --yes skills add oil-oil/oil-tone --skill oil-tone | 支线 ②③：仓库描述、README、Release 说明的文案口径 |

## 自定义配置

第一次用到下面这些技能或工作流时,先问用户一次,再把结果记到对应位置;不改技能文件,不记密钥值。

- 暂无登记。需要用户本人配置时,用 `wf.py config <工作流> --needs "要定什么" --where "记在哪"`(工作流级)或 `wf.py link ... --config ...`(技能级)登记。

## 凭据与配置

本清单不记录任何密钥值。需要你自行准备的项目：

- 暂无登记；如果用到了需要密钥的步骤，用 `wf.py link <工作流> <技能> --credentials "需要什么、放在哪"` 补上。

## 恢复步骤

1. 先跑自检：`py -3 scripts/check_deps.py`（若存在）或 `wf.py deps <工作流>`。
2. 缺的按上表安装；可自动补装的用 `wf.py deps <工作流> --fix`，逐项确认后执行。
3. 用 `wf.py check <工作流>` 核对每个技能的版本是否和登记时一致。
4. 按「自定义配置」逐项确认；待配置的先问用户，不要替用户选。
5. 凭据按「凭据与配置」一节自行准备，不要写进本目录。
