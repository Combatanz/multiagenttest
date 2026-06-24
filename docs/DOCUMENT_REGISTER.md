# Markdown 文档登记表

最后更新：2026-06-24

本文档用于登记项目中所有 Markdown 文件的分类、用途、读者和当前状态。它是后续整理、归档和交接的主索引。

## 1. 状态定义

| 状态 | 含义 |
|---|---|
| 现行基准 | 当前建议优先阅读，可作为项目事实入口 |
| 参考资料 | 内容仍有参考价值，但可能不是最新事实 |
| 历史档案 | 保留用于追溯迁移、修复、早期方案，不建议作为当前实现依据 |
| 用户指南 | 面向使用或测试流程，可直接给测试人员参考 |

## 2. 文档分类总览

| 路径 | 分类 | 状态 | 主要读者 | 用途 |
|---|---|---|---|---|
| `README.md` | 项目入口 | 现行基准 | 全员 | 企业级项目入口、启动方式、文档导航 |
| `docs/README.md` | 文档中心 | 现行基准 | 全员 | 统一文档入口、阅读路径、维护规则 |
| `docs/PROJECT_BRIEF.md` | 项目总览 | 现行基准 | 项目负责人、开发、测试、AI 助手 | 当前真实状态、架构、模块、接口、风险 |
| `docs/DOCUMENT_REGISTER.md` | 文档治理 | 现行基准 | 文档维护者、开发负责人 | 管理所有 Markdown 的分类和可信度 |
| `docs/OPERATIONS_GUIDE.md` | 运行维护 | 现行基准 | 开发、测试、运维 | 启动、验证、日志、排障 |
| `project/README.md` | 项目说明 | 现行基准 | 开发 | 模块化项目说明和目录导航 |
| `project/QUICK_START.md` | 快速开始 | 参考资料 | 开发、测试 | 快速启动，部分规模数据可能过期 |
| `project/ARCHITECTURE.md` | 架构设计 | 参考资料 | 后端、架构、AI 助手 | 系统分层、Agent 工作流、数据流 |
| `project/SESSION_LOG.md` | 变更记录 | 参考资料 | 开发、AI 助手 | 历史上下文、修复记录、技术债 |
| `project/REFACTOR_REPORT.md` | 重构报告 | 历史档案 | 开发负责人 | 记录早期模块化重构成果 |
| `project/VERIFICATION_REPORT.md` | 验证报告 | 历史档案 | 测试、开发负责人 | 记录早期验收结果，部分数据可能过期 |
| `README_REFACTOR.md` | 重构总结 | 历史档案 | 开发负责人 | 根目录重构完成总结 |
| `MIGRATION_GUIDE.md` | 迁移指南 | 历史档案 | 维护人员 | 从单体版本迁移到 `project/` 的说明 |
| `IMPROVEMENT_GUIDE.md` | 改进方案 | 历史档案 | 产品、开发 | 早期问答体验优化方案 |
| `QUICK_FIX.md` | 快速修复清单 | 历史档案 | 开发 | 早期复制粘贴式修复方案 |
| `TONGUE_TEST_FIX_REPORT.md` | 舌面修复报告 | 参考资料 | 测试、开发 | 舌面摄像头和报告生成修复说明 |
| `TONGUE_TEST_USER_GUIDE.md` | 舌面使用指南 | 用户指南 | 测试、演示人员 | 舌面测试操作、拍摄技巧、FAQ |
| `skills/multiagent-project-governance/SKILL.md` | Skill 入口 | 现行基准 | AI 助手、开发负责人 | MultiAgent 开发、GitHub 协作、版本治理的可复用规则 |
| `skills/multiagent-project-governance/references/architecture-rules.md` | Skill 参考 | 现行基准 | AI 助手、开发 | MultiAgent 架构、Agent 边界、报告和前端修改规则 |
| `skills/multiagent-project-governance/references/github-workflow.md` | Skill 参考 | 现行基准 | 开发负责人、开发 | GitHub Issue、分支、PR、项目看板和模板规则 |
| `skills/multiagent-project-governance/references/version-management.md` | Skill 参考 | 现行基准 | 开发负责人、发布负责人 | 语义化版本、发布、标签、热修复和变更记录 |
| `skills/multiagent-project-governance/references/quality-gates.md` | Skill 参考 | 现行基准 | 开发、测试、AI 助手 | 测试、评审、安全和交付验收门禁 |

## 3. 分类说明

### 3.1 项目入口类

- `README.md`
- `docs/README.md`
- `project/README.md`

这些文档负责给新成员建立项目整体认识。后续对外演示、交付或新同事加入时，应先从这些文档开始。

### 3.2 架构与开发类

- `docs/PROJECT_BRIEF.md`
- `project/ARCHITECTURE.md`
- `project/SESSION_LOG.md`

这些文档负责解释系统为什么这样设计、模块如何协作、历史上做过哪些关键决策。

### 3.3 运行维护类

- `docs/OPERATIONS_GUIDE.md`
- `project/QUICK_START.md`

这些文档负责指导启动、验证、排障和联调。

### 3.4 测试验收类

- `TONGUE_TEST_USER_GUIDE.md`
- `TONGUE_TEST_FIX_REPORT.md`
- `project/VERIFICATION_REPORT.md`

这些文档负责说明如何测试、如何复现、如何判断功能是否可用。

### 3.5 历史迁移类

- `README_REFACTOR.md`
- `MIGRATION_GUIDE.md`
- `IMPROVEMENT_GUIDE.md`
- `QUICK_FIX.md`
- `project/REFACTOR_REPORT.md`

这些文档具有追溯价值，但其中的代码规模、文件行数、接口描述可能已被后续开发改变。使用时应结合当前代码核对。

### 3.6 Skill 与协作治理类

- `skills/multiagent-project-governance/SKILL.md`
- `skills/multiagent-project-governance/references/architecture-rules.md`
- `skills/multiagent-project-governance/references/github-workflow.md`
- `skills/multiagent-project-governance/references/version-management.md`
- `skills/multiagent-project-governance/references/quality-gates.md`

这些文档用于让后续 AI 助手和不同开发人员遵循同一套 MultiAgent 架构、GitHub 协作、版本发布和质量检查规则。

## 4. 当前已知过期点

以下历史结论不再作为当前事实：

- “所有文件小于 300 行”：当前 `project/frontend/html_content.py` 和 `project/frontend/gradio_ui.py` 已超过 300 行。
- “项目只有 32 个 Python 文件”：当前 `project/` 下已有 35 个 Python 文件。
- “最大单文件 191 行”：当前最大 Python 文件是 `project/frontend/html_content.py`。
- “健康检查路径 `/api/health`”：当前可用路径是 `/api/ping`。

## 5. 后续整理建议

短期：

- 保持历史文档原位，避免影响现有引用。
- 新增功能只更新 `docs/` 和对应代码附近文档。
- 逐步把旧文档中的过期数字替换为“历史状态”说明。

中期：

- 将根目录历史文档迁移到 `docs/archive/`，并在根目录保留跳转说明。
- 将 `project/ARCHITECTURE.md` 拆分为当前架构、接口规范、数据模型、Agent 设计四个文件。
- 将 `project/SESSION_LOG.md` 拆分为 `CHANGELOG.md` 和 `DECISIONS.md`。

长期：

- 建立发布版本号、变更日志和验收清单。
- 接入自动化文档检查，避免接口、模型名和启动命令与代码不一致。
- 将 `skills/multiagent-project-governance/assets/github/.github/` 中的模板复制到仓库根目录 `.github/`，启用 GitHub Issue、PR 和 CI 基线。
