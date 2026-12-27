# 贡献指南与团队协作规范

本文件补充说明 `env_monitor_system` 的团队协作流程（GitHub）。

## 分支模型

- `main`：稳定分支，始终可运行、测试通过；禁止直接推送，所有变更通过 Pull Request 合并；
- `feature/<功能>`：功能分支，一个分支只做一件事，从最新 `main` 切出；
- 合并方式：PR 使用 **Create a merge commit**（`--no-ff`），保留分支历史；合并后删除功能分支。

## 提交信息规范

| 前缀 | 含义 |
| --- | --- |
| `feat:` | 新功能 |
| `fix:` | 修复缺陷 |
| `docs:` | 文档 / 报告 |
| `test:` | 测试 |
| `chore:` | 初始化、配置、清理 |

## Pull Request 与 Code Review

1. `git switch -c feature/<功能>` → 小步 `git add` / `git commit` → `git push -u origin feature/<功能>`；
2. 在 GitHub 网页发起 Pull Request（模板见 `.github/pull_request_template.md`），填写目的、变更清单、自测结果；
3. 至少 1 名队友在 **Files changed** 中逐行审查并评论；作者修改后重新 push；
4. Reviewer 点击 **Review changes → Approve**；作者或 Reviewer 点击 **Create a merge commit** 合并，随后 **Delete branch**；
5. 合并后成员 `git switch main && git pull` 同步主干。

## 审查清单

- [ ] 代码能按 README 运行，`python -m unittest discover -s tests -v` 通过（7/7）
- [ ] 函数职责单一、命名清晰，必要的注释与文档字符串
- [ ] 无硬编码绝对路径与临时文件；`.gitignore` 生效
- [ ] 缺失值、异常值、除零等边界处理合理
- [ ] 真实数据来源与清洗口径可追溯，报告数字与 `outputs/` 一致
- [ ] 提交信息与分支命名规范

## 仓库

https://github.com/Alsjfks/env-monitor-system
