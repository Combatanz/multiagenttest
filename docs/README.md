# 文档中心

本目录是项目的企业化文档入口，用于把分散在根目录和 `project/` 目录下的 Markdown 文档统一分类、汇总和说明。

## 1. 使用原则

新成员或外部协作者不要直接从历史报告开始阅读，应先阅读本目录下的现行基准文档：

| 顺序 | 文档 | 作用 |
|---|---|---|
| 1 | [PROJECT_BRIEF.md](PROJECT_BRIEF.md) | 快速理解项目目标、架构、模块和当前状态 |
| 2 | [DOCUMENT_REGISTER.md](DOCUMENT_REGISTER.md) | 查看所有 Markdown 的分类、用途和可信度 |
| 3 | [OPERATIONS_GUIDE.md](OPERATIONS_GUIDE.md) | 启动、测试、排障、运行维护 |
| 4 | [../project/ARCHITECTURE.md](../project/ARCHITECTURE.md) | 深入阅读历史架构设计细节 |
| 5 | [../project/SESSION_LOG.md](../project/SESSION_LOG.md) | 查看开发过程、问题修复和决策记录 |
| 6 | [../skills/multiagent-project-governance/SKILL.md](../skills/multiagent-project-governance/SKILL.md) | 后续 MultiAgent 开发、GitHub 协作、版本治理的可复用 Skill |

## 2. 文档分层

### A. 现行基准文档

这些文档代表当前项目的主入口和真实状态：

- [../README.md](../README.md)
- [PROJECT_BRIEF.md](PROJECT_BRIEF.md)
- [DOCUMENT_REGISTER.md](DOCUMENT_REGISTER.md)
- [OPERATIONS_GUIDE.md](OPERATIONS_GUIDE.md)
- [../project/README.md](../project/README.md)
- [../skills/multiagent-project-governance/SKILL.md](../skills/multiagent-project-governance/SKILL.md)

### B. 架构与开发参考

用于了解模块边界、数据流和后续开发方式：

- [../project/ARCHITECTURE.md](../project/ARCHITECTURE.md)
- [../project/SESSION_LOG.md](../project/SESSION_LOG.md)
- [../project/QUICK_START.md](../project/QUICK_START.md)

### C. 测试与验收资料

用于验证功能和追溯质量检查：

- [../project/VERIFICATION_REPORT.md](../project/VERIFICATION_REPORT.md)
- [../TONGUE_TEST_FIX_REPORT.md](../TONGUE_TEST_FIX_REPORT.md)
- [../TONGUE_TEST_USER_GUIDE.md](../TONGUE_TEST_USER_GUIDE.md)

### D. 历史迁移与修复资料

这些文档记录重构、迁移和早期改动方案，保留用于追溯，不应直接覆盖当前事实：

- [../README_REFACTOR.md](../README_REFACTOR.md)
- [../MIGRATION_GUIDE.md](../MIGRATION_GUIDE.md)
- [../IMPROVEMENT_GUIDE.md](../IMPROVEMENT_GUIDE.md)
- [../QUICK_FIX.md](../QUICK_FIX.md)
- [../project/REFACTOR_REPORT.md](../project/REFACTOR_REPORT.md)

### E. Skill 与协作治理

用于后续 AI 助手和开发人员在同一套规则下进行 MultiAgent 开发、GitHub 项目管理、版本治理和质量检查：

- [../skills/multiagent-project-governance/SKILL.md](../skills/multiagent-project-governance/SKILL.md)
- [../skills/multiagent-project-governance/references/architecture-rules.md](../skills/multiagent-project-governance/references/architecture-rules.md)
- [../skills/multiagent-project-governance/references/github-workflow.md](../skills/multiagent-project-governance/references/github-workflow.md)
- [../skills/multiagent-project-governance/references/version-management.md](../skills/multiagent-project-governance/references/version-management.md)
- [../skills/multiagent-project-governance/references/quality-gates.md](../skills/multiagent-project-governance/references/quality-gates.md)

## 3. 推荐阅读路径

### 项目负责人/产品负责人

1. [PROJECT_BRIEF.md](PROJECT_BRIEF.md)
2. [DOCUMENT_REGISTER.md](DOCUMENT_REGISTER.md)
3. [../project/SESSION_LOG.md](../project/SESSION_LOG.md)

### 后端开发

1. [PROJECT_BRIEF.md](PROJECT_BRIEF.md)
2. [../project/ARCHITECTURE.md](../project/ARCHITECTURE.md)
3. [OPERATIONS_GUIDE.md](OPERATIONS_GUIDE.md)
4. [../project/SESSION_LOG.md](../project/SESSION_LOG.md)

### 前端开发

1. [PROJECT_BRIEF.md](PROJECT_BRIEF.md)
2. [OPERATIONS_GUIDE.md](OPERATIONS_GUIDE.md)
3. [../TONGUE_TEST_USER_GUIDE.md](../TONGUE_TEST_USER_GUIDE.md)

重点注意：

- iPad 前端入口在 `project/frontend/html_content.py`。
- Gradio 后台入口在 `project/frontend/gradio_ui.py`。
- `html_content.py` 当前是 base64 HTML 加字符串补丁结构，修改前请先备份并运行测试。

### 测试人员

1. [OPERATIONS_GUIDE.md](OPERATIONS_GUIDE.md)
2. [../TONGUE_TEST_USER_GUIDE.md](../TONGUE_TEST_USER_GUIDE.md)
3. [../TONGUE_TEST_FIX_REPORT.md](../TONGUE_TEST_FIX_REPORT.md)
4. [../project/VERIFICATION_REPORT.md](../project/VERIFICATION_REPORT.md)

### 新 AI 助手交接

1. [PROJECT_BRIEF.md](PROJECT_BRIEF.md)
2. [DOCUMENT_REGISTER.md](DOCUMENT_REGISTER.md)
3. [../skills/multiagent-project-governance/SKILL.md](../skills/multiagent-project-governance/SKILL.md)
4. [../project/SESSION_LOG.md](../project/SESSION_LOG.md)
5. 当前代码文件：`project/main.py`、`project/config/settings.py`、`project/agents/*`、`project/backend/api/*`、`project/frontend/*`

## 4. 文档维护规范

- 当前事实变更，优先更新 `README.md`、`docs/PROJECT_BRIEF.md`、`docs/OPERATIONS_GUIDE.md`。
- 新增或废弃 Markdown，必须更新 `docs/DOCUMENT_REGISTER.md`。
- 修改 MultiAgent 架构、GitHub 流程、版本治理或质量门禁时，应同步更新 `skills/multiagent-project-governance/`。
- 历史报告不建议删除，除非确认其已归档并有替代说明。
- 文档中的日期必须使用明确日期，例如 `2026-06-24`，不要只写“今天”“最近”。
- 若文档描述与代码冲突，以代码和 `docs/` 现行基准文档为准。
