# 蔡文姬体质检测系统

这是项目的企业级入口文档。新成员、交付方、测试人员和后续 AI 助手应优先从这里进入，再按角色阅读 `docs/` 下的分类文档。

## 1. 项目定位

**蔡文姬体质检测系统** 是一个本地化 AI 体质检测与报告生成应用，面向 iPad 前端体验和 Gradio 管理后台测试场景。

核心能力：

- iPad 端拍照、问答、报告展示。
- Gradio 后台分模式测试：舌面测试、问诊测试、整体测试、脉诊测试、设备观测。
- 本地 Ollama 多模型协作。
- 舌面图像观察、问答信息收集、最终体质状态与调理建议生成。
- 第三方平台客户、脉诊、报告数据查询。
- 本地 JSON 记忆存储。

## 2. 当前主项目

当前主维护目录是：

```text
project/
```

历史单体文件仍保留在根目录，用于迁移追溯和对照：

```text
app_integrated.py
app_integrated_new.py
patch_app.py
```

日常开发请以 `project/` 下的模块化版本为准。

## 3. 快速启动

```powershell
cd G:\MultiagentTest\project
pip install -r requirements.txt
python main.py
```

默认访问地址：

- iPad 前端：http://localhost:8000/
- Gradio 管理后台：http://localhost:8000/gradio
- Ollama 连通性检查：http://localhost:8000/api/chat/test
- 存活检查：http://localhost:8000/api/ping

## 4. 模型依赖

本项目默认使用本地 Ollama 模型：

| 场景 | 模型 | 用途 |
|---|---|---|
| 舌面图像观察 | `qwen3-vl:8b` | 识别舌质、舌苔、舌形和体质倾向 |
| 问答收集 | `deepseek-r1:14b` | 多轮问答、自然追问、字段收集 |
| 报告整理 | `qwen3.5:9b` | 整合视觉结果和问答记录，生成最终建议 |

启动前建议确认：

```powershell
ollama serve
ollama list
```

## 5. 文档入口

企业化文档入口统一放在 [docs/README.md](docs/README.md)。

建议阅读顺序：

1. [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md) - 项目总览与当前真实状态。
2. [docs/DOCUMENT_REGISTER.md](docs/DOCUMENT_REGISTER.md) - 所有 Markdown 文件的分类、用途和状态。
3. [docs/OPERATIONS_GUIDE.md](docs/OPERATIONS_GUIDE.md) - 启动、验证、排障和运行维护。
4. [project/ARCHITECTURE.md](project/ARCHITECTURE.md) - 历史架构设计，作为细节参考。
5. [project/SESSION_LOG.md](project/SESSION_LOG.md) - 变更记录、历史问题与修复背景。
6. [skills/multiagent-project-governance/SKILL.md](skills/multiagent-project-governance/SKILL.md) - MultiAgent 开发、GitHub 协作、版本治理 Skill。

## 6. 当前代码结构

```text
project/
├── main.py                    # FastAPI 入口，挂载 iPad 前端和 Gradio 后台
├── config/                    # 配置、模型、产品映射、平台 API 参数
├── prompts/                   # 系统提示词
├── agents/                    # Vision / Inquiry / Synthesis Agent
├── backend/
│   ├── api/                   # FastAPI 路由
│   ├── models/                # 会话、记忆数据模型
│   ├── services/              # Ollama、平台 API、记忆服务
│   └── utils/                 # 时间、加密、通用辅助函数
└── frontend/                  # iPad HTML 前端与 Gradio 后台
```

## 7. 当前注意事项

- `project/frontend/html_content.py` 是 base64 内嵌 HTML 加运行时字符串补丁，不是常规模板文件，修改时要谨慎验证。
- `project/frontend/gradio_ui.py` 和 `project/frontend/html_content.py` 当前已经是大文件，历史文档中的“所有文件小于 300 行”已不再完全准确。
- `/api/health` 当前不是有效接口，健康检查应使用 `/api/ping`。
- Windows 终端运行测试脚本时建议设置 UTF-8 输出，避免中文和符号打印失败：

```powershell
$env:PYTHONIOENCODING='utf-8'
python test_tongue_features.py
```

## 8. 文档治理原则

- `README.md` 和 `docs/` 是当前事实入口。
- `skills/multiagent-project-governance/` 是后续 MultiAgent 开发和 GitHub 治理的可复用 Skill。
- 根目录和 `project/` 中的旧报告类文档保留为历史资料，不直接作为当前状态判断依据。
- 任何新增功能应同步更新 `docs/PROJECT_BRIEF.md` 和 `docs/DOCUMENT_REGISTER.md`。
- 任何运行方式、端口、模型、平台配置变更应同步更新 `docs/OPERATIONS_GUIDE.md`。
