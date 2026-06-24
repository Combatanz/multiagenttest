# 蔡文姬 · 中医四诊仪

## 项目结构

```
project/
├── main.py                          # 启动入口
├── __init__.py                      # 项目包
├── config/
│   └── settings.py                  # 配置管理（约280行）
├── prompts/
│   └── system_prompt.txt            # 底层系统提示词（纯文本）
├── agents/
│   ├── __init__.py
│   ├── inquiry_agent.py             # 问诊 Agent 主模块（约150行）
│   └── inquiry_skills/
│       ├── __init__.py
│       ├── prompts.py               # 问诊 Agent 提示词（约60行）
│       └── skills.py                # 问诊 Agent 技能（约120行）
├── backend/
│   ├── __init__.py
│   ├── api/                         # API 路由（模块化）
│   │   ├── __init__.py              # 路由汇总
│   │   ├── health.py                # 健康检查（约45行）
│   │   ├── chat.py                  # Ollama 代理（约60行）
│   │   ├── pulse.py                 # 脉诊查询（约50行）
│   │   ├── reports.py               # 报告查询（约50行）
│   │   ├── customers.py             # 客户数据（约50行）
│   │   └── memory.py                # 记忆接口（约25行）
│   ├── models/                      # 数据模型
│   │   ├── __init__.py
│   │   ├── session.py               # 会话状态（约45行）
│   │   └── memory.py                # 记忆存储（约75行）
│   ├── services/                    # 业务逻辑
│   │   ├── __init__.py
│   │   ├── ollama_service.py        # Ollama 调用（约105行）
│   │   ├── platform_service.py      # 平台 API（约110行）
│   │   └── memory_service.py        # 记忆服务（约50行）
│   └── utils/                       # 工具函数
│       ├── __init__.py
│       ├── time_utils.py            # 时间工具（约20行）
│       ├── crypto.py                # 加密工具（约35行）
│       └── helpers.py               # 辅助函数（约95行）
└── frontend/
    ├── __init__.py
    ├── html_content.py              # HTML 前端（base64 内嵌）
    └── gradio_ui.py                 # Gradio 管理后台（约250行）
```

## 设计特点

### 1. **模块化架构**
- 每个文件的代码行数严格控制在 300 行以内
- 各模块职责明确，便于扩展和维护
- API、服务、模型、工具分离

### 2. **提示词管理**
- **底层指示词** (`prompts/system_prompt.txt`)：一个独立的纯文本文件，包含系统级提示词
- **Agent 提示词** (`agents/inquiry_skills/prompts.py`)：Agent 运行时使用的动态提示词
- 提示词与代码分离，便于修改和版本控制

### 3. **Agent 模块化**
- **Agent 主模块** (`agents/inquiry_agent.py`)：Agent 核心逻辑
- **Agent Skills** (`agents/inquiry_skills/`)：Skills 和指示词在单独的子文件夹
- 新增 Agent 时，只需创建新的文件夹，包含 `prompts.py` 和 `skills.py`

### 4. **前后端分离**
- **前端** (`frontend/`)：HTML 内容和 Gradio UI
  - `html_content.py`：base64 编码的 iPad 三屏前端
  - `gradio_ui.py`：管理后台界面
- **后端** (`backend/`)：API、服务、模型、工具
  - `api/`：RESTful API 路由（6 个模块）
  - `services/`：业务逻辑（Ollama、平台、记忆）
  - `models/`：数据模型（会话、记忆）
  - `utils/`：通用工具函数

## 功能完整性

所有原项目功能已保留：

### iPad 前端
- ✅ 三屏滑动界面
- ✅ 实时聊天
- ✅ 图像上传
- ✅ 进度显示

### API 功能
- ✅ `/api/chat` - Ollama 代理（解决跨域）
- ✅ `/api/pulse` - 手机号查脉诊
- ✅ `/api/reports` - 全量脉诊报告
- ✅ `/api/customers` - 全量客户数据
- ✅ `/api/memory` - 记忆查询
- ✅ `/api/ping` - 存活检测
- ✅ `/api/chat/test` - Ollama 连通性检测

### Gradio 管理后台
- ✅ 问诊 Agent（多轮对话）
- ✅ 图像识别（舌/面图像）
- ✅ 报告生成（7 部分完整报告）
- ✅ 手机号查询脉诊报告
- ✅ 进度显示和会话管理

### Agent 系统
- ✅ 问诊数据收集
- ✅ 信息自动抽取
- ✅ 智能递进式提问
- ✅ 完整报告生成
- ✅ 本地记忆存储

## 新增功能

### 1. **提示词隔离**
- 底层指示词独立为文本文件，易于修改和管理
- Agent 提示词动态加载，支持运行时修改

### 2. **Agent 扩展性**
- 新增 Agent 只需创建文件夹 `agents/{agent_name}_skills/`
- 包含 `prompts.py`（提示词）和 `skills.py`（技能）
- 自动支持技能继承和 Agent 链接

### 3. **代码质量**
- 每个文件控制在 300 行以内，易于阅读和修改
- 完整的类型提示和文档字符串
- 清晰的模块依赖关系

## 启动方式

```bash
# 进入项目目录
cd project/

# 启动服务
python main.py
```

访问：
- **iPad 前端**：http://localhost:8000
- **Gradio 后台**：http://localhost:8000/gradio

## 依赖

见 `requirements.txt`：
- fastapi
- uvicorn
- gradio
- requests
- pillow
- pydantic
- ollama（可选，本地调用）
- pycryptodom（可选，AES 解密）

## 后续扩展

### 添加新的 Agent

1. 创建文件夹：`agents/{new_agent}_skills/`
2. 创建 `prompts.py`（提示词）
3. 创建 `skills.py`（技能函数）
4. 在 `agents/{new_agent}.py` 中实现 Agent 类
5. 在 `main.py` 或 Gradio 中注册 Agent

### 添加新的 API

1. 在 `backend/api/` 中创建新文件（如 `xxx.py`）
2. 定义 API 路由和处理函数
3. 在 `backend/api/__init__.py` 中注册路由

### 添加新的服务

1. 在 `backend/services/` 中创建新文件（如 `xxx_service.py`）
2. 实现服务类和方法
3. 在其他模块中导入和使用

---

**开发者**：有方大健康
**版本**：1.0.0
**最后更新**：2024
