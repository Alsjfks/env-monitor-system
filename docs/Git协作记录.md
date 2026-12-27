# Git 协作记录与 GitHub 协作说明

## 1. 本机版本库配置

```bash
cd env_monitor_system
git init -b main
git config user.name  "Python Experiment Team"
git config user.email "team@example.local"
git config core.quotepath false      # 让 git log/status 正常显示中文文件名
```

## 2. 分支模型

| 分支 | 用途 | 合并方式 |
| --- | --- | --- |
| `main` | 稳定主线，随时可运行、测试通过 | — |
| `feature/data-cleaning` | 数据加载与清洗模块 + 原始模拟数据 | merge --no-ff |
| `feature/analysis` | 统计分析模块 + 单元测试 | merge --no-ff |
| `feature/visualization` | 可视化模块 | merge --no-ff |
| `feature/report` | 运行输出、项目报告与本文档 | merge --no-ff |
| `feature/docs-update` | 文档更新（用于演示冲突产生与解决） | merge（人工解决冲突后提交） |

## 3. 典型命令

```bash
# 基本命令：状态、暂存、提交、查看历史
git status
git add <文件>
git commit -m "feat: 添加数据清洗模块"
git log --oneline --graph --all --decorate
git diff

# 分支与合并
git switch -c feature/data-cleaning      # 新建并切换到功能分支
git switch main
git merge --no-ff feature/data-cleaning -m "merge: 合并数据清洗分支"
git branch -d feature/data-cleaning      # 合并后删除已合并分支

# 远程协作（在 GitHub 创建团队仓库后执行）
git remote add origin https://github.com/<组织或账号>/env-monitor-system.git
git push -u origin main
git push -u origin feature/analysis
```

## 4. 冲突产生的原因与解决过程（README.md）

1. `main` 上把 README「优化建议」第 1 条改为「**数据源真实化与自动化**：接入真实空气质量发布平台 API」。
2. `feature/docs-update` 从较早的 `main` 切出，把同一行改为「**数据来源**：优先接入城市空气质量实时发布平台」。
3. 在 `main` 执行 `git merge feature/docs-update`：
   ```
   CONFLICT (content): Merge conflict in README.md
   Automatic merge failed; fix conflicts and then commit the result.
   ```
4. `git status` 显示 `both modified: README.md`，打开文件看到冲突标记：
   ```
   <<<<<<< HEAD
   1. 数据源真实化与自动化：...
   =======
   1. 数据来源：优先接入城市空气质量实时发布平台...
   >>>>>>> feature/docs-update
   ```
5. 人工合并为一条兼顾双方意思的文字，删除 `<<<<<<<`、`=======`、`>>>>>>>` 标记；
6. `git add README.md` → `git commit -m "merge: 解决 README 分支冲突"`；
7. `git log --oneline --graph --all` 确认合并提交存在，`git status` 显示 working tree clean。

## 5. GitHub 团队协作流程（Pull Request / Code Review）

> 受实验环境限制，以下远程步骤未实际执行（无 GitHub 团队账号/令牌）；本机已完整演练分支、合并与冲突解决。

1. **创建团队仓库**：由队长在 GitHub 新建组织/仓库 `env-monitor-system`（可私有），邀请成员为 Collaborators；添加 `.gitignore`（Python 模板）与 README。
2. **克隆与分支**：成员 `git clone <url>`；每个需求从 `main` 切出 `feature/<功能>` 分支开发，禁止直接向 `main` 推送。
3. **小步提交**：提交信息遵循 `feat/fix/docs/test/chore` 前缀，一次提交只做一件事。
4. **推送并发起 Pull Request**：`git push -u origin feature/<功能>`，在 GitHub 上点击 *Compare & pull request*，填写：
   - 变更目的与关联 Issue；
   - 变更内容清单；
   - 自测结果（`python main.py` 正常、`python -m unittest` 6/6 通过）；
   - 截图/图表（如适用）。
5. **Code Review**：至少 1 名队友在 Files changed 里逐行评论；作者修改后重新 push，Reviewer 点击 *Approve*。
6. **合并**：检查 CI（可选 GitHub Actions）通过后，使用 *Squash and merge* 或 *Create a merge commit* 合并；删除功能分支。
7. **分支保护**：Settings → Branches → 保护 `main`：Require PR、Require review、Require status checks。
8. **同步主干**：合并后成员 `git switch main && git pull`，再开新分支，避免长时间偏离主干产生冲突。

### PR 审查清单（Code Review Checklist）

- [ ] 代码能在干净环境按 README 运行，测试全部通过
- [ ] 函数职责单一、命名清晰，有必要的注释与文档字符串
- [ ] 没有硬编码的绝对路径与提交进仓库的临时文件（`.gitignore` 生效）
- [ ] 对缺失值、异常值、除零等边界情况有处理
- [ ] 新增图表/输出能由脚本复现，报告中的数字与输出一致
- [ ] 提交信息规范、分支命名规范

## 6. 本次提交记录

见同目录 `git_history.txt`（`git log --graph --oneline --all --decorate` 的输出）以及 `git_log_full.txt`（含每次提交的文件变更统计）。

## 7. 第二轮更新：更换为真实监测数据

第一轮项目使用模拟数据搭建了完整流程。第二轮在 `main` 上完成真实数据接入，并保留全部历史提交：

1. 数据：下载 UCI Beijing Multi-Site Air Quality Data Set（ID 501，DOI: 10.24432/C5RK5G），从 12 个国控站点中选取 6 个（东四、天坛、奥体中心、昌平、怀柔、定陵），原始小时记录 210,384 行，数值未改动；
2. 清洗/统计/可视化模块改写为适配真实小时数据：短缺口（≤6 小时）线性插值、日均要求有效小时数 ≥18、按 HJ 633-2012 由 PM2.5/PM10 计算颗粒物口径 AQI、年度趋势（2014—2016）；
3. 单元测试由 6 个更新为 7 个，覆盖 IAQI/AQI 分段断点、有效小时数校验、年度趋势方向等，运行结果 `Ran 7 tests ... OK`；
4. 输出与报告全部按真实数据重新生成，详见 `README.md`、`reports/项目报告.md` 与 `outputs/summary.json`；
5. 提交历史用 `git log --graph --oneline --all --decorate` 导出到 `docs/git_history.txt`。

## 8. 本机裸仓库模拟远程的协作演练（clone / push / PR 模拟；非 GitHub）

当前环境访问 github.com 超时，也没有团队 GitHub 账号，因此无法在 GitHub 上真实创建团队仓库。为把大纲要求的 `clone / push / Pull Request / Code Review` 流程真正跑一遍，本机用 **bare 裸仓库充当远程**完成了如下演练（完整命令与输出见 `docs/git_remote_rehearsal.txt`）：

- 远程（模拟）：`远程仓库演练/env_monitor_system.git`（`git init --bare -b main`）；实际项目 `origin` 指向它并 `git push -u origin main`；
- 克隆：`git clone .../env_monitor_system.git reviewer_clone` 得到“队友 B（本地模拟）”的独立工作副本，配置其本地身份 Reviewer B (local simulation) <reviewer.b@example.local>；
- 功能分支：在克隆中 `git switch -c feature/data-dictionary`，在 README 补充「数据口径复核记录」，`git add / git commit` 后 `git push -u origin feature/data-dictionary`；
- 审查合并：实际项目 `git fetch origin`，`git log --oneline main..origin/feature/data-dictionary` 与 `git diff --stat main origin/feature/data-dictionary` 查看变更（README.md +9 行），确认单元测试 7/7 通过后 `git merge --no-ff origin/feature/data-dictionary` 并 `git push origin main`；
- 清理与同步：克隆中 `git switch main && git pull` 同步合并结果，`git push origin --delete feature/data-dictionary` 删除远程功能分支，`git fetch --prune` 后远程只剩 `origin/main`。

> 必须说明：这是**本机裸仓库模拟远程**的流程演练，不是真实 GitHub 协作；没有 GitHub 网页上的 Pull Request、队友在线 Review 或分支保护。GitHub 上的对应操作即：Push 功能分支后在网页发起 PR、Reviewer 在 Files changed 评论并 Approve、点击 Merge，再 Delete branch。

## 9. 真实 GitHub 仓库（已上线）

- 仓库地址：**https://github.com/Alsjfks/env-monitor-system**（Public，所有者 Alsjfks），创建日期 2026-12-27；
- 本地实际项目已把 `origin` 指向 `https://github.com/Alsjfks/env-monitor-system.git`（原本机裸仓库改名为 `local-rehearsal` 保留作演练记录）；
- 已真实执行 `git push -u origin main`：`* [new branch] main -> main`，本地 `main` 跟踪 `origin/main`，首次推送后远程 `main` 为提交 69f9939（27 次提交历史）；
- 后续协作：从 `main` 切出功能分支 `feature/github-collaboration-docs`，新增 `.github/pull_request_template.md`、`.github/ISSUE_TEMPLATE/task.md`、`CONTRIBUTING.md` 并在 README 增加仓库链接，提交后 `git push -u origin feature/github-collaboration-docs`，通过 GitHub Pull Request 由真人 Reviewer 审查后合并。PR 及 Review 记录见下文「10. Pull Request 与 Code Review 记录」；
- 本节起记录真实 GitHub 上的协作事实；第 7、8 节的本机演练仅作为前期流程练习保留。

## 10. Pull Request 与 Code Review 记录（真实 GitHub，已完成）

以下记录全部来自 GitHub REST API 的真实返回，原始 JSON 证据保存在 `docs/github_evidence/`，不是本地模拟。

| 项目 | 真实记录 |
| --- | --- |
| 仓库 | https://github.com/Alsjfks/env-monitor-system （Public，所有者 Alsjfks） |
| Pull Request | **#1** https://github.com/Alsjfks/env-monitor-system/pull/1 ，MERGED |
| PR 标题 | docs: 新增 PR/Issue 模板与团队协作规范，记录真实 GitHub 仓库信息 |
| 来源分支 → 目标分支 | feature/github-collaboration-docs → main |
| PR 提交 | `e672906` 新增 PR/Issue 模板与协作规范（PR 模板、Issue 模板、CONTRIBUTING.md、README 仓库链接、Git 记录第 9 节）；`41390e1` 运行环境切换为 Anaconda Distribution 的 py310 环境（Python 3.10.22） |
| 变更规模 | 5 个文件，+102 / −1 行，可自动合并、无冲突 |
| 队友与权限 | 通过 GitHub API 邀请真实队友账号 **yuanming-123** 为 Collaborator（permission=push，201 Created）；对方接受邀请后 `GET /repos/.../collaborators/yuanming-123` 返回 204（已是 Collaborator）；PR requested_reviewers 成功加入 `yuanming-123`（201 Created） |
| 真实 Code Review | **yuanming-123 提交 APPROVED**：review id `6520789596`，state `APPROVED`，submitted_at `2026-12-27T10:50:32Z`（北京时间 18:50:32），body = “1good” |
| 合并 | 合并人 **Alsjfks**，merged_at `2026-12-27T10:52:14Z`（北京时间 18:52:14），merge_method=merge（保留 merge commit）；merge_commit_sha = `f7c2942b3f0fd7a88ad584bf7cf7f118e4893260`（短 `f7c2942`）；commit message 中注明 `Approved-by: yuanming-123 (GitHub review id 6520789596)` |
| 分支清理 | 远程分支 `feature/github-collaboration-docs` 已删除（DELETE refs API 返回 204），远程只剩 `main`；本地 main 已 fast-forward 到 `f7c2942`，本地功能分支已删除 |
| 证据文件 | `docs/github_evidence/pr1_before_merge.json`（合并前 PR 元数据 + 完整 reviews 数组）、`pr1_merge_response.json`（合并响应）、`pr1_after_merge.json`（合并后 PR 对象）、`README.md` |

至此，模板、规范、真实仓库、真实 push、真实功能分支、真实 PR、真实队友 Approve、真实合并与分支清理全部闭环；第 7、8 节的本机演练仅作为前期流程练习保留。
