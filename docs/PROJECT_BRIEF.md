# 项目总览

最后更新：2026-06-24

本文档描述项目当前真实状态，用于新成员交接、企业内部评审和后续 AI 助手快速理解项目。

## 1. 项目名称

蔡文姬体质检测系统

## 2. 项目目标

构建一个本地化 AI 体质检测应用，通过舌面图像、问答信息和平台数据生成体质状态与调理建议。

项目不是医疗诊疗系统，输出内容应保持在日常体质管理、生活方式建议和产品推荐范围内。

## 3. 当前能力范围

| 能力 | 当前状态 | 说明 |
|---|---|---|
| iPad 前端 | 已接入 | 根路径 `/` 返回三屏/多入口前端 |
| Gradio 管理后台 | 已接入 | `/gradio` 提供测试和管理入口 |
| 舌面测试 | 已接入 | `/api/tongue/analyze` 走视觉模型和整理模型 |
| 问答测试 | 已接入 | `deepseek-r1:14b` 负责自然问答 |
| 整体测试 | 已接入 | 图片可选，有图先视觉观察，无图直接问答 |
| 脉诊查询 | 已接入接口 | 通过第三方平台 API 查询 |
| 客户数据 | 已接入接口 | 通过第三方平台 API 查询 |
| 本地记忆 | 已接入基础版本 | JSON 存储，后续可升级数据库 |
| 设备观测 | 预留入口 | 当前主要是 UI 入口，待接入设备状态 |

## 4. 技术栈

| 层级 | 技术 |
|---|---|
| 后端框架 | FastAPI |
| 管理后台 | Gradio |
| iPad 前端 | HTML5 + CSS + JavaScript，base64 内嵌 |
| AI 运行环境 | Ollama |
| 视觉模型 | `qwen3-vl:8b` |
| 问答模型 | `deepseek-r1:14b` |
| 报告整理模型 | `qwen3.5:9b` |
| 外部平台 | `https://api.shewenzhongyi.com` |
| 本地存储 | JSON 文件 |

## 5. 当前代码规模

截至 2026-06-24 的本地统计：

| 指标 | 数值 |
|---|---|
| `project/` 下 Python 文件数 | 35 |
| Python 总行数 | 约 3854 行 |
| 平均文件行数 | 约 110 行 |
| 最大 Python 文件 | `project/frontend/html_content.py`，约 805 行 |
| 超过 300 行的 Python 文件 | 2 个 |

超过 300 行的文件：

- `project/frontend/html_content.py`：约 805 行
- `project/frontend/gradio_ui.py`：约 782 行

说明：早期重构文档中的“全部文件小于 300 行”属于当时状态，已不再代表当前代码规模。

## 6. 项目目录职责

```text
project/
├── main.py                    # 应用入口，挂载 API、iPad 前端、Gradio 后台
├── config/                    # 配置、模型、产品映射、平台 API 参数
├── prompts/                   # 系统提示词
├── agents/                    # 多 Agent 逻辑
├── backend/                   # 后端 API、服务、模型、工具
└── frontend/                  # iPad 前端和 Gradio 后台
```

### 6.1 `main.py`

负责：

- 设置运行环境变量。
- 清理 Gradio 缓存。
- 创建 FastAPI 应用。
- 注册 API 路由。
- 返回 iPad HTML 前端。
- 挂载 Gradio 后台。
- 自动寻找可用端口。

### 6.2 `config/`

核心文件：`project/config/settings.py`

负责：

- Ollama API 地址和超时。
- 多模型配置。
- 体质到产品的映射。
- 问答必收集字段。
- 第三方平台 API 配置。
- AES 解密配置。

### 6.3 `agents/`

核心文件：

- `vision_agent.py`
- `inquiry_agent.py`
- `synthesis_agent.py`
- `inquiry_skills/`

职责：

- `VisionAgent`：使用 `qwen3-vl:8b` 观察舌面图像。
- `InquiryAgent`：统一调度视觉、问答、报告整理流程。
- `SynthesisAgent`：使用 `qwen3.5:9b` 生成最终 Markdown 报告。
- `inquiry_skills`：问答提示词、问答调用、报告触发判断。

### 6.4 `backend/`

核心子目录：

- `api/`：FastAPI 路由。
- `services/`：业务服务。
- `models/`：会话和记忆模型。
- `utils/`：时间、解密、辅助函数。

### 6.5 `frontend/`

核心文件：

- `html_content.py`：iPad 前端，base64 HTML 加补丁逻辑。
- `gradio_ui.py`：Gradio 管理后台。

注意：

`html_content.py` 不是普通 HTML 模板。它会先解码内嵌 HTML，再通过字符串替换注入当前入口页、舌面测试、报告按钮和模型分流逻辑。修改前建议先导出实际 HTML 并验证页面行为。

## 7. 核心工作流

### 7.1 舌面单项测试

```text
用户拍照/上传舌面图像
  -> 前端压缩图片
  -> POST /api/tongue/analyze
  -> VisionAgent 调用 qwen3-vl:8b
  -> SynthesisAgent 调用 qwen3.5:9b
  -> 返回舌面观察报告
```

### 7.2 问答单项测试

```text
用户输入近期身体反馈
  -> chat_with_user
  -> OllamaService.quick_chat
  -> deepseek-r1:14b 生成下一轮问题
  -> 收集结构化字段
  -> 用户点击生成报告
  -> SynthesisAgent 生成问答整理报告
```

### 7.3 整体测试

```text
可选上传舌面图像
  -> 有图：VisionAgent 先生成视觉中间结果
  -> 无图：跳过视觉分析
  -> InquiryAgent 多轮问答
  -> 达到条件或用户强制生成
  -> SynthesisAgent 整合视觉结果、问答记录、结构化字段
  -> 输出最终体质状态与调理建议
```

## 8. API 总览

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/` | iPad 前端 |
| `GET` | `/api/ping` | 存活检查 |
| `GET` | `/api/chat/test` | Ollama 连通性检查 |
| `POST` | `/api/chat` | Ollama 代理，支持 `model_role` 分流 |
| `POST` | `/api/tongue/analyze` | 舌面图像分析和报告整理 |
| `GET` | `/api/pulse?phone=` | 按手机号查询脉诊报告 |
| `GET` | `/api/reports` | 查询平台报告列表 |
| `GET` | `/api/customers` | 查询平台客户列表 |
| `GET` | `/api/memory?phone=` | 查询本地用户记忆 |

## 9. 报告输出要求

最终报告固定为 7 个部分：

```text
## 1. 身体状态概览
## 2. 舌面观察与问答要点
## 3. 体质辨别
## 4. 调理方向
## 5. 饮食推荐
## 6. 按摩点与艾灸点
## 7. 推荐产品
```

推荐产品必须来自配置表，不允许模型编造。

## 10. 重要约束

- 不输出医疗化表达，例如诊断、治疗、病因、疾病、检查、医院、处方、药物等。
- 将“症状/不适”统一替换为“身体反馈”或“近期感受”。
- 模型输出中的 `<think>...</think>` 需要剥离。
- 舌面请求和通用聊天请求中的同步 Ollama 调用应放到线程池，避免阻塞 FastAPI 事件循环。

## 11. 当前风险与治理建议

| 风险 | 影响 | 建议 |
|---|---|---|
| `html_content.py` 过大且依赖字符串补丁 | 前端修改风险高 | 中期拆成真实 HTML 模板或构建脚本 |
| `gradio_ui.py` 过大 | 后台维护成本上升 | 按页面拆分为 `frontend/gradio_pages/` |
| 历史文档数据过期 | 新成员容易误读 | 使用 `docs/` 作为现行入口 |
| 本地 JSON 记忆存储 | 并发和审计能力有限 | 后续迁移到数据库 |
| 平台 API `verify=False` | 生产安全风险 | 正式环境应配置证书校验 |
| `/api/health` 不存在 | 外部监控可能误配 | 统一使用 `/api/ping` 或新增别名 |

## 12. 近期建议优先级

P0：

- 保持 `/api/tongue/analyze`、`/api/chat`、`/api/chat/test` 稳定。
- 确认三模型在目标机器可运行。
- 更新测试脚本输出编码，避免 Windows GBK 问题。

P1：

- 拆分 `html_content.py` 的生成链路。
- 拆分 `gradio_ui.py`。
- 持久化 `workflow_trace`。

P2：

- 增加单元测试和端到端测试。
- 增加 API 文档和接口示例。
- 建立版本发布记录。
