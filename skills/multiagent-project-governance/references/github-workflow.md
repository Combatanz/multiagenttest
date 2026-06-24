# GitHub 工作流

当设置 GitHub、规划协作、创建 Issue、准备 Pull Request、决定分支命名或管理多名开发者时，使用本参考。

## 1. 必需的 GitHub 运行模式

项目必须通过 GitHub 管理：

- GitHub 仓库是协作事实来源。
- GitHub Issues 跟踪任务、缺陷、决策和验收标准。
- GitHub Projects 跟踪工作状态。
- 非平凡变更必须使用 Pull Request。
- 每个 Pull Request 都要运行 CI 检查。
- 标签和 GitHub Releases 标记可交付版本。
- 分支保护防止直接推送到受保护分支。

## 2. 分支策略

使用轻量主干开发模型：

| 分支 | 用途 |
|---|---|
| `main` | 稳定、可发布代码 |
| `develop` | 多名开发者同时活跃时的可选集成分支 |
| `feature/<issue>-short-name` | 新功能 |
| `fix/<issue>-short-name` | 缺陷修复 |
| `docs/<issue>-short-name` | 仅文档变更 |
| `refactor/<issue>-short-name` | 内部代码重构 |
| `release/vX.Y.Z` | 发布前稳定化 |
| `hotfix/vX.Y.Z-short-name` | 紧急生产修复 |

分支名应简短、可搜索：

```text
feature/42-tongue-report-export
fix/57-chat-timeout
docs/63-github-governance
```

## 3. Issue 规则

每个非平凡任务都应有 Issue。

Issue 必须包含：

- 背景
- 范围
- 验收标准
- 受影响模块
- 测试要求
- 文档影响
- 版本/发布影响

推荐标签：

```text
类型:功能
类型:缺陷
类型:文档
类型:重构
类型:测试
类型:基础设施
区域:前端
区域:API
区域:Agent
区域:提示词
区域:模型
区域:文档
区域:GitHub
优先级:P0
优先级:P1
优先级:P2
状态:阻塞
状态:待评审
```

## 4. Pull Request 规则

每个 PR 都应包含：

- 关联 Issue：`Closes #<id>` 或 `Refs #<id>`
- 变更摘要
- 受影响架构区域
- 已执行验证
- UI/API 行为相关的截图或日志
- 文档更新
- 风险和回滚说明

PR 应保持可评审：

- 优先小 PR。
- 把纯格式化变更和行为变更分开。
- 避免无关重构。
- 除非必要，不提交生成物或二进制产物。

## 5. 提交规则

使用 Conventional Commits：

```text
feat(agent): 增加工作流追踪持久化
fix(api): 避免舌面分析阻塞事件循环
docs(governance): 增加 GitHub 项目治理流程
refactor(frontend): 拆分 Gradio 测试面板
test(tongue): 覆盖报告生成失败路径
chore(ci): 增加编译和烟雾检查
```

允许的提交类型：

```text
feat, fix, docs, refactor, test, chore, ci, build, perf, revert
```

这些类型是通用工具和自动化发布系统识别的约定，保留英文。

## 6. GitHub 项目看板

使用这些列：

```text
待整理
已准备
进行中
评审中
验证中
已完成
已阻塞
```

用里程碑管理发布：

```text
v0.2.0-alpha
v0.3.0-beta
v1.0.0
```

## 7. 分支保护

至少保护 `main`：

- 合并前必须有 Pull Request。
- 至少需要一名审批人。
- CI 检查必须通过。
- 对话必须全部解决。
- 禁止强制推送。
- 禁止删除分支。

团队规模变大时，也保护 `develop`。

## 8. GitHub 资产

使用内置模板：

```text
skills/multiagent-project-governance/assets/github/.github/
```

启用 GitHub 流程时，把它们复制到仓库根目录：

```text
.github/
├── ISSUE_TEMPLATE/
├── pull_request_template.md
└── workflows/
```

如果仓库的命令不同，复制前先审查模板内容。
