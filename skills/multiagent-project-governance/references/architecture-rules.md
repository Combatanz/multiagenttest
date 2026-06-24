# MultiAgent 架构规则

当变更影响 Agent、提示词、模型路由、API、前端行为、平台集成、报告或记忆时，使用本参考。

## 1. 当前产品形态

本项目是一个本地化 AI 体质检测系统。当前主维护应用位于 `project/`。

核心运行文件：

- FastAPI 应用：`project/main.py`
- iPad 前端：`project/frontend/html_content.py`
- Gradio 后台界面：`project/frontend/gradio_ui.py`
- API 路由：`project/backend/api/`
- 服务层：`project/backend/services/`
- Agent：`project/agents/`
- 配置和模型映射：`project/config/settings.py`
- 系统提示词：`project/prompts/system_prompt.txt`

主要接口：

- `GET /`
- `GET /api/ping`
- `GET /api/chat/test`
- `POST /api/chat`
- `POST /api/tongue/analyze`
- `GET /api/pulse?phone=`
- `GET /api/reports`
- `GET /api/customers`
- `GET /api/memory?phone=`

除非新增了兼容路由，否则不要把 `/api/health` 写成当前可用的健康检查接口。

## 2. Agent 职责

Agent 职责必须保持清晰：

| Agent | 职责 | 默认模型 |
|---|---|---|
| Vision Agent | 观察舌面图像并输出视觉发现 | `qwen3-vl:8b` |
| Inquiry Agent | 管理多轮问答、必收字段、流程路由和工作流决策 | `deepseek-r1:14b` |
| Synthesis Agent | 整合图像观察和问答数据，生成最终报告 | `qwen3.5:9b` |

不要让一个 Agent 悄悄接管另一个 Agent 的职责。确实需要跨 Agent 行为时，应把它表达为 `InquiryAgent` 或服务层中的编排逻辑，而不是隐藏在提示词耦合里。

## 3. 分层规则

遵守这些边界：

- API 路由负责校验请求、调用服务/Agent、格式化响应。
- 服务层封装外部系统和可复用业务操作。
- Agent 封装提示词、模型调用和工作流决策。
- 配置集中管理模型名称、超时、产品映射、平台 API 参数和必收字段。
- 前端文件负责用户交互和展示状态。

避免：

- 从前端代码直接调用 Ollama。
- 在配置之外重复写模型名称，除非有明确兼容原因。
- 配置中已有产品映射时，还把产品推荐直接写死在提示词里。
- 把平台 API 凭证写入源码。
- 让路由文件膨胀成大型业务逻辑模块。

## 4. 报告规则

最终报告必须保持批准过的七段结构：

```text
## 1. 身体状态概览
## 2. 舌面观察与问答要点
## 3. 体质辨别
## 4. 调理方向
## 5. 饮食推荐
## 6. 按摩点与艾灸点
## 7. 推荐产品
```

推荐产品必须来自配置中的产品映射。不要允许模型自行编造产品。

避免医疗化表述，例如诊断、治疗、病因、处方、药物或医院指引。优先使用日常体质管理、生活方式建议和身体反馈语言。

向用户展示最终内容前，必须剥离模型输出中的 `<think>...</think>`。

## 5. 前端规则

`project/frontend/html_content.py` 当前是 base64 HTML 加运行时字符串补丁，属于高风险文件：

- 重大修改前导出或检查实际生成的 HTML。
- 修改后验证 iPad 页面。
- 避免无关字符串补丁扰动。
- 中期优先迁移为真实模板或前端构建流程。

`project/frontend/gradio_ui.py` 也已经较大。后续做实质性修改时，优先把页面拆成更小模块。

## 6. 运行规则

- 尽量不要在 FastAPI 事件循环中直接执行同步模型调用。
- 保留 `/api/ping` 作为轻量存活检查。
- 保持 `/api/chat/test` 聚焦于 Ollama 和模型可用性。
- 平台 API 失败时给出用户可读错误，但不要泄露密钥。
- 把本地 JSON 记忆视为开发阶段持久化方案，不要当作企业级存储。

## 7. 文档规则

出现以下变化时，必须在同一个变更中更新文档：

- 接口行为变化。
- 模型名称或角色变化。
- 启动命令或验证命令变化。
- 报告结构变化。
- 历史文档变得容易误导。
- GitHub 流程、分支策略或发布策略变化。

当前状态更新通常应落在：

- `README.md`
- `docs/PROJECT_BRIEF.md`
- `docs/OPERATIONS_GUIDE.md`
- `docs/DOCUMENT_REGISTER.md`
- `project/README.md`
