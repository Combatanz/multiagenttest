# 蔡文姬体质检测系统 - 项目说明

最后更新：2026-06-24

本目录是当前主维护项目。根目录中的 `app_integrated.py`、`app_integrated_new.py` 和相关修复脚本为历史单体版本与迁移资料，日常开发以本目录为准。

## 1. 快速入口

```powershell
cd G:\MultiagentTest\project
pip install -r requirements.txt
python main.py
```

访问：

- iPad 前端：http://localhost:8000/
- Gradio 管理后台：http://localhost:8000/gradio
- Ollama 连通性检查：http://localhost:8000/api/chat/test
- 存活检查：http://localhost:8000/api/ping

## 2. 企业化文档入口

完整文档已统一整理到：

```text
../docs/
```

建议优先阅读：

- [../README.md](../README.md) - 仓库级项目入口。
- [../docs/README.md](../docs/README.md) - 文档中心。
- [../docs/PROJECT_BRIEF.md](../docs/PROJECT_BRIEF.md) - 当前真实状态和项目总览。
- [../docs/DOCUMENT_REGISTER.md](../docs/DOCUMENT_REGISTER.md) - 所有 Markdown 文件分类。
- [../docs/OPERATIONS_GUIDE.md](../docs/OPERATIONS_GUIDE.md) - 启动、测试、排障、运行维护。

## 3. 项目定位

本项目是一个本地化 AI 体质检测系统，主要提供：

- iPad 前端拍照、问答和报告展示。
- Gradio 管理后台分模式测试。
- 舌面图像观察。
- 多轮问答信息收集。
- 最终体质状态与调理建议生成。
- 第三方平台客户、脉诊、报告数据查询。
- 本地用户记忆。

## 4. 核心模型

| 场景 | 模型 | 说明 |
|---|---|---|
| 舌面图像观察 | `qwen3-vl:8b` | Vision Agent |
| 问答收集 | `deepseek-r1:14b` | Inquiry Agent |
| 报告整理 | `qwen3.5:9b` | Synthesis Agent |

模型配置在：

```text
config/settings.py
```

## 5. 当前目录结构

```text
project/
├── main.py                    # FastAPI 入口，挂载 API、iPad 前端、Gradio 后台
├── requirements.txt           # Python 依赖
├── config/                    # 配置、模型、平台 API、产品映射
├── prompts/                   # 系统提示词
├── agents/                    # 多 Agent 工作流
├── backend/
│   ├── api/                   # API 路由
│   ├── models/                # 数据模型
│   ├── services/              # 业务服务
│   └── utils/                 # 工具函数
└── frontend/                  # iPad 前端与 Gradio 后台
```

## 6. 核心模块说明

| 模块 | 关键文件 | 职责 |
|---|---|---|
| 启动入口 | `main.py` | 创建 FastAPI、注册 API、返回前端、挂载 Gradio |
| 配置 | `config/settings.py` | 模型、产品、字段、平台 API、超时等 |
| 提示词 | `prompts/system_prompt.txt` | 系统级提示词，控制语气、报告格式、禁用表达 |
| Agent | `agents/` | 视觉、问答、报告整理 |
| API | `backend/api/` | 聊天代理、舌面分析、平台查询、记忆查询 |
| 服务 | `backend/services/` | Ollama、平台 API、本地记忆 |
| 前端 | `frontend/` | iPad HTML 和 Gradio 后台 |

## 7. 主要接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/` | iPad 前端 |
| `GET` | `/api/ping` | 存活检查 |
| `GET` | `/api/chat/test` | Ollama 连通性检查 |
| `POST` | `/api/chat` | Ollama 代理，支持模型角色分流 |
| `POST` | `/api/tongue/analyze` | 舌面图像分析和报告整理 |
| `GET` | `/api/pulse?phone=` | 脉诊查询 |
| `GET` | `/api/reports` | 报告查询 |
| `GET` | `/api/customers` | 客户查询 |
| `GET` | `/api/memory?phone=` | 本地记忆查询 |

## 8. 开发注意事项

- `frontend/html_content.py` 是 base64 HTML 加字符串补丁，不是普通模板，修改后必须打开页面验证。
- `frontend/gradio_ui.py` 当前包含多个后台页面，后续建议按页面拆分。
- 旧文档中的代码行数和“所有文件小于 300 行”等结论是历史状态，当前事实以 `docs/PROJECT_BRIEF.md` 为准。
- 健康检查使用 `/api/ping`，不是 `/api/health`。
- Windows 下运行测试脚本建议设置：

```powershell
$env:PYTHONIOENCODING='utf-8'
```

## 9. 基础验证

```powershell
cd G:\MultiagentTest
python -m compileall project
$env:PYTHONIOENCODING='utf-8'
python test_tongue_features.py
```

## 10. 后续治理方向

- 拆分 `frontend/html_content.py`。
- 拆分 `frontend/gradio_ui.py`。
- 将 `workflow_trace` 持久化。
- 增加 API 文档、单元测试、端到端测试。
- 引入正式日志、权限控制和部署配置。
