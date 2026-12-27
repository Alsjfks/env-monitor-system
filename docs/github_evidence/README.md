# GitHub 真实协作证据（PR #1）

本目录保存 **真实 GitHub** 操作返回的原始 JSON（GitHub REST API，2026-12-27），用于证明实验四的 GitHub 团队协作已在线上真实完成，不是本机模拟。所有内容均来自公开仓库 https://github.com/Alsjfks/env-monitor-system 。

## 事实摘要

| 项目 | 值 |
| --- | --- |
| 仓库 | `Alsjfks/env-monitor-system`（Public） |
| Pull Request | **#1** https://github.com/Alsjfks/env-monitor-system/pull/1 — 标题「docs: 新增 PR/Issue 模板与协作规范，记录真实 GitHub 仓库信息」 |
| 状态 | **merged = true**，merged_at `2026-12-27T10:52:14Z`（北京时间 18:52:14），merged_by `Alsjfks` |
| 合并提交 | `f7c2942b3f0fd7a88ad584bf7cf7f118e4893260`（短 `f7c2942`） |
| 合并方式 | Merge pull request（保留 merge commit） |
| PR 提交 | `e672906`（新增 PR/Issue 模板、CONTRIBUTING.md、README 仓库链接、Git 记录第 9 节）；`41390e1`（运行环境切换为 Anaconda Distribution 的 py310 环境，Python 3.10.22） |
| 变更规模 | 5 个文件，+102 / −1 行 |
| Reviewer | **yuanming-123**（真实队友 GitHub 账号；接受 Collaborator 邀请，写权限） |
| Review 状态 | **APPROVED**；Review ID `6520789596`；submitted_at `2026-12-27T10:50:32Z`（北京时间 18:50:32）；body “1good” |
| 功能分支 | 合并后已删除 `feature/github-collaboration-docs`（API 204）；远程仅剩 `main` |
| 本地同步 | 本地 `main` 已 fast-forward 到 `f7c2942`，跟踪 `origin/main` |

## 文件说明

- `pr1_before_merge.json`：合并前通过 `GET /repos/Alsjfks/env-monitor-system/pulls/1`、`GET .../pulls/1/reviews` 保存的 PR 元数据与全部 Review 记录（其中 `user.login = yuanming-123`、`state = APPROVED`、`id = 6520789596`、`submitted_at = 2026-12-27T10:50:32Z`、`body = "1good"`）。
- `pr1_merge_response.json`：`PUT /repos/Alsjfks/env-monitor-system/pulls/1/merge` 的返回：`{"http_status":200,"response":{"sha":"f7c2942...","merged":true,"message":"Pull Request successfully merged"}}`。
- `pr1_after_merge.json`：合并后再次 `GET .../pulls/1` 的完整 PR 对象（`merged = true`、`merged_by.login = Alsjfks`、`merge_commit_sha = f7c2942...`、`state = closed`）。
- （上述文件不含任何访问令牌或密码；不记录认证凭据，仅保存 GitHub 公开 API 返回内容。）

## 关于截图

合并发生时 `github.com` 网页访问不稳定（`api.github.com` 始终可用），因此本目录以 GitHub API 原始返回作为可核验证据，未能截取到合并后 PR 页面的清晰截图；可直接打开 https://github.com/Alsjfks/env-monitor-system/pull/1 查看 Merged 状态与 `yuanming-123` 的 Approved 记录。
