---
name: multiagent-project-governance
description: 蔡文姬体质检测系统及同类 AI MultiAgent 项目的架构治理、开发流程、GitHub 协作、版本管理、文档治理和交付质量规则。用于 Codex 需要规划、实现、重构、评审、编写文档、发布版本、引导新开发者、设置 GitHub 项目管理、执行分支/PR/版本规则，或在本 MultiAgent 仓库中做架构决策的场景。
---

# MultiAgent 项目治理

## 核心规则

把这个仓库当作一个由 GitHub 管理的 MultiAgent 产品，而不是零散脚本集合。保留当前模块化架构，保持文档和代码同步，并把所有非平凡变更纳入可追溯的 Issue、分支、Pull Request、检查和版本记录。

## 项目基准

修改行为之前，先阅读当前基准文档：

1. `README.md`
2. `docs/PROJECT_BRIEF.md`
3. `docs/OPERATIONS_GUIDE.md`
4. `docs/DOCUMENT_REGISTER.md`
5. `project/README.md`

当文档和代码冲突时，以代码作为最终事实来源。只要代码变更影响架构、API、模型名称、启动命令或用户可见行为，就必须在同一个变更中更新相关文档。

## 工作分类

编辑前先判断任务类型：

| 任务类型 | 必读参考 |
|---|---|
| Agent 工作流、模型路由、提示词、报告生成 | `references/architecture-rules.md` |
| GitHub 设置、分支策略、Issue/PR 流程、标签、项目看板 | `references/github-workflow.md` |
| 发布、变更日志、标签、语义化版本、热修复 | `references/version-management.md` |
| 测试、评审、文档、安全、交付验收 | `references/quality-gates.md` |

只加载当前任务需要的参考文件，避免无关上下文干扰判断。

## 默认开发流程

1. 从当前代码和 `docs/` 同步上下文。
2. 识别受影响层级：前端、API、服务、Agent、配置、提示词、文档或 GitHub 流程。
3. 除非行为本身要求跨层改动，否则保持变更范围收敛。
4. 保持 MultiAgent 职责分离：
   - Vision Agent 负责观察图像。
   - Inquiry Agent 负责多轮信息收集和流程路由。
   - Synthesis Agent 负责生成最终结构化报告。
   - Services 封装 Ollama、平台 API、记忆存储等外部系统。
   - API 路由保持为服务和 Agent 的轻量适配层。
5. 按风险比例新增或更新测试/检查。
6. 公共行为变化时，同步更新文档和版本说明。
7. 以 GitHub Pull Request 的形式准备变更，PR 中写清 Issue 链接、变更摘要、验证方式和上线风险。

## GitHub 是强制要求

项目管理必须以 GitHub 为中心：

- 用 GitHub Issues 或 GitHub Projects 跟踪工作。
- 非平凡变更必须使用分支。
- 通过 Pull Request 做评审和追溯。
- 合并前要求 CI 检查。
- 用标签和 Releases 管理可交付版本。
- 不把密钥写入 Git 历史。
- 用户可见变化必须进入变更日志或发布说明。

启用仓库流程时，以 `assets/github/.github/` 中的模板作为 Issue、PR 和 CI 的起点。

## 本项目采用的企业化标准

在本项目中，“企业化”指这些最低标准：

- 一个权威项目入口：根目录 `README.md`。
- 一个当前文档中心：`docs/`。
- 清楚区分当前基准、参考资料、用户指南和历史档案。
- 模块化源码结构，并有明确责任边界。
- GitHub 工作流覆盖 Issue、分支、评审、检查、发布和审计追溯。
- 可重复执行的本地验证命令。
- 代码和文档中不隐藏凭证。
- 使用版本发布，并记录兼容性和风险。
- 变更能被新开发者在没有私有上下文的情况下理解和评审。

这是面向小型 AI 产品团队的实用企业治理，不是繁重的大公司流程。

## 输出要求

使用这个 skill 时，输出中应包含：

- 受影响的架构区域。
- GitHub 跟踪要求：Issue、分支、PR、发布影响。
- 已执行或仍需执行的验证。
- 已更新或需要更新的文档。
- 是否影响版本号或发布说明。

不要在没有检查当前代码或询问缺失外部细节的情况下，编造医疗结论、模型能力、API 契约或 GitHub 仓库设置。
