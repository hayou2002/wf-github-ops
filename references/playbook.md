# 本地 Git 整理与 GitHub 上传 · 详细步骤

下面每个步骤都写了命令和判据。命令里的 `<技能目录>` 指这份工作流自己的目录，盘点和体检都用它自带的 `scripts/repo_scan.py`。

## 目录

- 名词速查（不懂就看这里）
- 现场情况
- 取舍规则（每趟先做这一件事）
- 底座（默认全走，按支线裁剪）：盘点 · 定范围与通道 · 上传前体检 · 整理与提交 · 推送 · 验证与记录
- 发版（Release，支线 ③/④ 共用）
- 日常同步、暂存与回滚
- 支线 ① 备份上传
- 支线 ② 首次建库或公开
- 支线 ③ 远端维护
- 支线 ④ 正式发布
- 下一步可以补什么

## 名词速查（不懂就看这里）

- 仓库（repo）：一个项目的档案柜，装着文件和全部历史。
- 副本 / worktree：同一个仓库的另一个工作目录，共享同一份历史；不是重复仓库，也不是可以直接删的备份。
- 提交（commit）：把这次的改动打包记一笔，附一句说明。
- 推送（push）：把本地记好的提交送到 GitHub。
- 分支（branch）：同一条线上的平行版本，`main` 是主线。
- 标签（tag）：给某一次提交起个好记的名字，比如 `v1.0`。
- 发布（Release）：在 GitHub 上把一个版本公开出来，写说明、放可下载的文件，一般挂在一个标签上。你要的就是这个。
- 问题（issue）：仓库里的留言板，记待办、报问题。这条流程里不做。
- PR（Pull Request）：把一份改动交出去给人看，通过后才并进主线。完整创建与合并交给 git-ship；本流程只做 PR 前后的同步与回读。
- 脱敏：把不该公开的内容（服务器地址、账号、客户名、本机目录）改掉或删掉再上传。

## 现场情况

不把某一台机器的仓库清单写死在本文件里。每次先跑 `repo_scan.py inventory` 读取远端、分支、未提交/未推送、落后/分叉、stash 和 worktree；个人仓库名、账号和路径只留在本地记录，不进公开工作流。
## 取舍规则（每趟先做这一件事）

不把这套流程和六个按需技能整包带上。每趟动手前：

1. 定支线：备份上传、首次公开、远端维护、正式发布，还是只走底座。
2. 逐条过技能，判「这次用得上吗」。用不上就不读、不写进本次记录，也不要为了走全流程硬凑。
3. 告诉用户结论：这次用哪几个、哪几个不用、为什么。一句话就够。

判断不了的先读那个技能的说明再定，不要先全读完再判断。

| 技能 | 什么情况用 | 什么情况不用 |
| --- | --- | --- |
| oil-explore | 目录陌生，或要判断一堆东西该不该整个传上去 | 这个仓库你天天在改，结构早就清楚 |
| oil-diff | 提交前想看清这轮到底改了什么、有没有夹带 | 改动很小，或你只想直接推 |
| oil-govern | 远端维护：分支、worktree、过期文档要体检 | 平时的一次上传 |
| git-ship | 你明确要走分支加 PR 再合并 | 默认的直推 main |
| beautify-github-readme | 仓库要见人，首页需要重做 | 私人备份仓、还没定型的仓库 |
| oil-tone | 要写对外文案：仓库描述、README、Release 说明 | 只推代码、没有对外文字 |

## 底座（默认全走，按支线裁剪）

### 步骤 1 · 盘点本机仓库

```bash
py -3 <技能目录>/scripts/repo_scan.py inventory "<要盘的目录>"
```

判据：每个仓库都要看清远端、当前分支、未提交数、未推送数、落后/分叉、stash、是 worktree 还是普通目录、有没有套在别的仓库里。

- 「未推送」数字大不等于出问题：档案仓只收精选内容，本地比远端多是设计如此。看到同远端出现多处，先跑 `git -C <路径> worktree list` 确认关系。
- 产出：仓库清单。用户不追问就不留成文件，说清结论即可。

### 步骤 2 · 定范围与通道

```bash
git -C <仓库> worktree list
git -C <仓库> remote -v
git -C <仓库> ls-remote --heads origin
```

判据：同一个远端只留一个正本，worktree 保留不动；嵌套仓库决定是排除还是保留；这次要传的内容范围说清楚再动手。

**通用脱敏边界**：

- 能进：脱敏后的文档、配置模板、脚本、索引。
- 不能进：任何凭据（token、口令、`.env`）、含本机绝对目录或服务器地址与账号的文件、大二进制、历史归档目录与会话散件 zip。
- 判定：跑步骤 3 的 `audit`，凡命中「含具体用户目录」「含根目录路径」「疑似密钥」的文件，要么改写要么不入库。
- 特殊通道（如精选档案仓）只在本地记录，不写进通用流程。

### 步骤 3 · 上传前体检

```bash
py -3 <技能目录>/scripts/repo_scan.py audit <仓库路径>
```

判据与处理：

| 命中 | 判据 | 怎么办 |
| --- | --- | --- |
| 凭据类文件被跟踪 | 必须为 0，退出码为 1 就是有 | 先轮换密钥，再从版本库移除并写进 `.gitignore`，补 `.env.example` |
| 超过 100 MB 的已跟踪文件 | GitHub 会拒绝 | 移出、Git LFS 或外部存储 |
| 超过 5 MB 的已跟踪文件 | 逐个确认 | 50 MB 以上考虑 LFS；对外仓库尽量移出 |
| 内容命中密钥或个人目录 | 私人备份仓可接受，对外仓库必须改 | 改写口径或排除该文件 |
| README | 必须有 | 没有就补一个能说清用途的 |
| LICENSE | 对外仓库建议有 | 私人备份仓可跳过 |

### 步骤 4 · 本地整理与提交

```bash
git -C <仓库> status --short
git -C <仓库> diff <文件>
git -C <仓库> add <明确列出的文件>
git -C <仓库> commit -m "<做了什么 + 为什么>"
```

判据：

- 一个主题一条提交，文档、脚本、配置分开；不要 `git add -A` 一把梭。
- 说明沿用仓库现有风格（先看 `git log --oneline -20`），写清做了什么和为什么，不写「更新」「修改」这类空话。
- 如果 diff 显示整个文件都变了（换行符或编码），先停下查原因，不要直接提交。
- 构建产物不靠手动删，交给 `.gitignore`；只有确认没被忽略才动手删。

### 步骤 5 · 推送

```bash
git -C <仓库> fetch origin
git -C <仓库> status -sb
git -C <仓库> pull --ff-only
git -C <仓库> push origin main
```

判据与处理：

- 认证走 Windows 凭据管理器：需要时会弹窗，填 GitHub 账号和一个有 repo 权限的 token，不要用密码。
- 认证失败先看 `git remote -v` 里有没有被写进地址的 token；有就换成干净地址，别把 token 留在配置里。
- 推送前先看这次要推的提交清单（`git log --oneline @{u}..HEAD`），确认没有夹带。
- 必须先问用户再做的动作：强推（`--force`）、覆盖远端历史、改仓库可见性。
- 远端结构性的动作(新建仓库、改描述与 topics、发 Release、删分支与标签)优先用 `scripts/gh_cli.py` 调 `gh`,命令见支线 2、3；`gh` 明确失败时才退回 `scripts/gh_api.py`。
- 改 README 是本地文件改动,走底座 4 提交推送,不要跑去网页上编辑。
- 需要用户看效果、确认可见性,或 API 报 403/429 时,再开浏览器带用户一起点,不要只丢一段文字让他自己找按钮。

### 步骤 6 · 验证与记录

```bash
git -C <仓库> fetch origin
git -C <仓库> log --oneline -3 origin/main
```

判据：远端确实有你刚推的提交；绑定了 CI/部署就看 Checks/Deployment；PR 在云端合并后，本地 `main` 必须 `pull`。推完必须回头看一次，`push` 没报错不等于远端就是想要的样子。

记录：这次踩到的坑写进 `habits.md`；留下的待办告诉用户。

## 发版（Release，支线 ③/④ 共用）

什么时候走:这次升了版本号,或用户要求发版。

1. 从干净的主分支开始，本地测试和构建通过；版本号、CHANGELOG 或 Release notes 同步。
2. 打 `vX.Y.Z` tag，确认它指向刚验证过的提交。
3. 先构建安装包/附件，算出大小和哈希，准备上传。
4. 建草稿 Release:`py -3 scripts/gh_cli.py release create vX.Y.Z -R <owner>/<repo> --draft --title vX.Y.Z --notes-file release-notes.md`，说明写这版改了什么、怎么验证。
5. 上传附件并核对大小、哈希和可下载性；确认无误后再发布。草稿阶段不要更新自动更新配置。
6. 发布后再更新版本检测/自动更新配置；先备份上一版，缓存时间设短。严重问题先回退上一版。
7. 回读 `py -3 scripts/gh_cli.py release view vX.Y.Z -R <owner>/<repo>`，确认 tag、标题、说明、附件和 latest 标记。

判据:Release 页面能看到这一版，附件能下载，tag 指向正确提交;没有 Release 不算发完。

## 日常同步、暂存与回滚

日常操作不另起支线，按 [daily-git.md](daily-git.md) 走：

- 先 `git status -sb` 和 `repo_scan.py inventory`，分清未提交、未推送、落后、分叉和 stash；分叉先看两边提交，不直接强推。
- 改到一半要切分支用 `git stash push -u -m "wip: ..."`；恢复后确认无误再 drop。
- 未推送的提交用 `reset` 撤回；已推送的用 `revert` 生成反向提交，不在共享分支强推。
- 云端合并 PR 后本地 `main` 必须 `pull --ff-only`；worktree 建好后补 `.env` 和依赖，合并完及时移除。
- 密钥已推上去先轮换，再 `git rm --cached` 并补 `.gitignore`；历史改写单独确认。

## README 与 SVG 门面(支线 ②/③ 共用)

什么时候走:仓库要见人,或用户明确要重做 README、加门面图。

新建仓库默认做 `hero.svg`,不用等用户提醒;README 第一段后嵌入,`alt` 写清这张图讲什么。

先定模式,只选一个:

- 只做视觉:用 `beautify-github-readme` 的 asset-only 模式,不改 README 文字。
- 重做整个 README:用它的 README 模式,按「hero → 证明 → 是什么 → 怎么用」重排。

默认产出纯 SVG,放在 `assets/readme/`:

| 文件 | 用途 |
| --- | --- |
| `hero.svg` | 首屏:名称 + 一句话价值 |
| `section-*.svg` | 分节标题,或流程/架构示意 |
| `badge-*.svg` | 需要时的小徽章 |

规则:

- 纯 SVG 优先;有动效需求才问用户要不要 GIF,SVG 留作回退。
- `viewBox` 用 1200,`width="100%"`,系统字体;不要脚本、`foreignObject`、远程字体。
- 正文、命令、表格、链接留在 Markdown;不要把整个 README 栅格化。
- README 模式跑 `python3 <beautify 目录>/scripts/audit_readme.py <README>`。
- 本地按 GitHub 宽度预览,看宽窄两档与明暗对比;SVG 文字不能被裁切。
- 署名徽章只在用户明确同意后加,不要默认塞。

hero 的 3 个方向、圆角裁切与四角透明验收见 [hero.md](hero.md)。

顺序:定模式 → 生成或修改 SVG → 用户同意后嵌入 README → 预览 → 底座 4 提交、5 推送、6 回读。

## 支线 ① · 备份上传

什么时候走：平时的改动要传上去，远端不改结构。

顺序：底座 1 → 2 → 3 → 4 → 5 → 6。档案仓那类仓库在步骤 5 用 worktree 通道。

用到：`oil-diff`（改动不小、想一次看清时）。

不用：门面技能、`oil-govern`、`git-ship`。

产出：远端已同步，并告诉用户推了哪些提交。

## 支线 ② · 首次建库或公开

什么时候走：一个本地目录第一次放上 GitHub，或者要把私人项目变成能见人的项目。

顺序：底座 1 → 2 → 公开自检（`oil-explore` 摸清结构；清掉调试输出、测试账号、本机路径和真实密钥；补 `.env.example`）→ 门面（`beautify-github-readme` 做首页、`oil-tone` 定文案）→ 底座 3 → 4 → 5（建库）→ 6。

**公开前必须处理**：内部服务器地址与端口、账号与口令、客户或平台名、本机绝对目录、内部工具名。拿不准的先问用户，不要自己决定。

**公开还是私有**：只给自己备份 → 私有；要给同事或客户看 → 公开，并且 LICENSE 与 README 都要有。

**新建仓库(默认走 gh CLI)**:

```bash
py -3 scripts/gh_cli.py repo create "<仓库名>" --public --description "<一句话>"
# 本地已有仓库并要直接推送时
py -3 scripts/gh_cli.py repo create "<仓库名>" --public --source . --remote origin --push

# gh 没有对应命令或明确失败时，才退回 API
py -3 scripts/gh_api.py create-repo --name "<仓库名>" --description "<一句话>"
```

1. 请求体里**不要**带 `auto_init`:勾了初始化 README / .gitignore / license 会让首次 `push` 被拒。
2. 可见性按上面第 2 条选;技能与工具类仓库通常公开,只给自己备份的用 `"private": true`。
3. 本地:`git -C <仓库> remote add origin https://github.com/<owner>/<仓库名>.git`;已有 origin 就 `git remote set-url`。
4. `git -C <仓库> push -u origin main`。
5. 门面顺手补齐:`description` 已在建库请求里给;topics 用 `py -3 scripts/gh_cli.py repo edit <owner>/<repo> --add-topic a --add-topic b`。
6. 验证:`py -3 scripts/gh_cli.py api repos/<owner>/<repo>/git/trees/main?recursive=1`,看文件是不是都到了。

API 拿不到权限或被限流时,退回 GitHub 网站:打开 `github.com/new` 建空库(同样不勾初始化),再按上面第 3 步接本地;推完刷新仓库页面,能看到文件和提交即算通过。

判据:仓库已建立,远端默认分支能看到本次文件与提交,README 与公开范围符合预期。
停点:建公开仓库、改可见性、推送首批文件前必须让用户确认;私有备份仓同样先说明范围。



## 支线 ③ · 远端维护

什么时候走：不改代码，只想收拾线上仓库。

顺序：`oil-govern` 体检分支、worktree 与过期文档 → 需要时 `beautify-github-readme` + `oil-tone` 更新门面 → 发 Release → 底座 6 验证。

只做三件事：仓库描述与 README、分支清理、发 Release。Issue 不做；PR 的创建与合并交给 git-ship。

清理分支前先 `git fetch --prune`，确认它已经合并进主线（`git branch --merged main`）；删远端分支与标签走 `gh` 或 REST API，执行前必须先问用户。

**版本号规则**：给别人用的项目用 `v1.0.0` 这种（加功能第二位加一，修小问题第三位加一，首个版本 `v1.0.0`）；只做备份、不发功能的仓库用日期式 `v2026.11.13`。标签名和 Release 标题用同一个版本号。

**发 Release(默认走 gh CLI)**:

```bash
py -3 scripts/gh_cli.py release create v0.1.0 -R <owner>/<repo> --title v0.1.0 --notes-file release-notes.md
# 删除旧 Release 与 tag
py -3 scripts/gh_cli.py release delete v0.0.9 -R <owner>/<repo> --yes
py -3 scripts/gh_cli.py api -X DELETE repos/<owner>/<repo>/git/refs/tags/v0.0.9
```

1. 版本号按上面的规则定;`tag_name` 和 `name` 用同一个。
2. 说明写三行就够:这次改了什么、怎么用、有没有要注意的。别把 README 全文贴进去。
3. 标签跟着 Release 一起建,不用先手动打 tag。
4. 要挂可下载文件时先建 Release,再往 `upload_url` 传附件;不想折腾就走网站拖拽。
5. 验证:`py -3 scripts/gh_cli.py release view v0.1.0 -R <owner>/<repo>`,确认版本号与说明都在。

退回网站:仓库页右侧 `Releases` → `Draft a new release`,填版本号 → `Create new tag on publish`。

判据:分支与标签清理后主线仍可正常拉取;Release 页面能看到对应版本、说明和附件。
停点:删除远端分支或标签、修改仓库描述与可见性前必须单独确认。


## 支线 ④ · 正式发布

什么时候走：明确要走分支加 PR 再合并。

顺序：`git-ship` 接管提交与推送，它自己切分支、提 PR、合并回 main；本工作流只在发布前后做体检与验证。

用到：`git-ship`。

不用：其余技能，只有需要改文档时才用门面技能。

提醒：`git-ship` 一调用就是全流程授权（会自动合并到 main），只在用户明确要求正式发布时才走这条。

判据：Checks 通过，PR 状态为 `MERGED`，远端头分支已清理，本地 `main` 已 `pull`；不是「已创建」或「已开启自动合并」。
停点：调用 `git-ship` 前必须由用户明确表达完整发布意图；只提 PR 或只推送不走这条。

后续可补：把「公开自检」做成自动检查（调试输出、测试账号、本机路径），并让 inventory 记住上次清单、只报变化。
