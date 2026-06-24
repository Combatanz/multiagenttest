# 蔡文姬项目 - 系统架构设计文档

> 文档状态：参考资料。本文仍可用于理解架构设计和模块边界；当前项目事实、代码规模和文档分类请优先查看 [../README.md](../README.md) 与 [../docs/README.md](../docs/README.md)。

**版本**：2.0.0  
**最后更新**：2026-06-11  
**设计者**：开发团队  
**读者**：后续开发者、系统维护人员、架构师  

---

## 📐 系统整体架构

### 系统分层图

```
┌──────────────────────────────────────────────────────────┐
│                    用户交互层 (Frontend)                  │
│  ┌──────────────────────────────────────────────────┐   │
│  │  iPad 三屏前端 (HTML5)  │  Gradio 管理后台        │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────────┬──────────────────────────────┘
                            │ HTTP/REST API
┌───────────────────────────▼──────────────────────────────┐
│                    应用层 (Application)                   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  FastAPI 应用框架 + 路由管理                       │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  API 路由层 (6个模块)                             │   │
│  │  ├─ health.py      (健康检查)                     │   │
│  │  ├─ chat.py        (Ollama代理)                  │   │
│  │  ├─ pulse.py       (脉诊查询)                     │   │
│  │  ├─ reports.py     (报告查询)                     │   │
│  │  ├─ customers.py   (客户管理)                     │   │
│  │  └─ memory.py      (记忆接口)                     │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────────┬──────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────┐
│                  Agent 逻辑层 (Agents)                    │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Vision Agent (qwen3-vl:8b)                       │   │
│  │  ├─ 舌面图像识别                                  │   │
│  │  └─ 舌面诊断报告生成                              │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Inquiry Agent (deepseek-r1:14b)                  │   │
│  │  ├─ 多轮对话管理                                  │   │
│  │  └─ 问诊信息收集                                  │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Synthesis Agent (qwen3.5:9b)                     │   │
│  │  ├─ 信息整合                                      │   │
│  │  └─ 最终报告生成                                  │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────────┬──────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────┐
│                业务逻辑层 (Services)                      │
│  ┌──────────────────────────────────────────────────┐   │
│  │  OllamaService        (模型调用)                  │   │
│  │  PlatformService      (平台API)                   │   │
│  │  MemoryService        (记忆管理)                  │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────────┬──────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────┐
│              数据模型层 (Models) + 工具层 (Utils)         │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Models                  Utils                    │   │
│  │  ├─ session.py          ├─ time_utils.py        │   │
│  │  └─ memory.py           ├─ crypto.py            │   │
│  │                         └─ helpers.py           │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────────┬──────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────┐
│              外部服务层 (External Services)               │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Ollama (本地大模型运行)                          │   │
│  │  ├─ qwen3-vl:8b      (视觉识别)                  │   │
│  │  ├─ deepseek-r1:14b  (推理对话)                  │   │
│  │  └─ qwen3.5:9b       (文本处理)                  │   │
│  │                                                  │   │
│  │  Platform API (第三方平台)                        │   │
│  │  ├─ 脉诊数据查询                                  │   │
│  │  ├─ 客户信息查询                                  │   │
│  │  └─ 报告数据获取                                  │   │
│  │                                                  │   │
│  │  本地存储 (JSON)                                  │   │
│  │  └─ tcm_memory.json  (用户记忆)                  │   │
│  └──────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────┘
```

---

## 🏗️ 核心模块详解

### 1. Frontend (前端层)

#### 1.1 HTML 前端 (`frontend/html_content.py`)
**职责**：提供 iPad 三屏交互界面  
**技术**：HTML5 + CSS3 + JavaScript  
**特性**：
- 响应式设计，适配 iPad
- 三屏滑动导航
- 实时消息显示
- 图像上传功能

**数据流**：
```
用户输入 
  ↓
JavaScript 事件
  ↓
HTTP POST /api/chat
  ↓
响应结果
  ↓
页面更新
```

#### 1.2 Gradio 后台 (`frontend/gradio_ui.py`)
**职责**：提供管理界面和测试工具  
**特性**：
- 问诊 Agent 测试界面
- 脉诊报告查询
- 会话管理
- 进度展示

**使用场景**：
- 开发测试
- 数据查询
- 系统监控

---

### 2. API 路由层 (`backend/api/`)

#### 设计原则
- **单一职责**：每个文件处理一个功能域
- **路由分离**：不同功能独立模块
- **错误处理**：统一的错误响应格式
- **验证**：输入数据有效性检查

#### 2.1 Health API (`health.py`)
```python
GET /ping                # 存活检测
GET /api/chat/test       # Ollama 连通性检查
```
**返回**：
```json
{
  "status": "ok",
  "models": ["qwen3-vl:8b", "deepseek-r1:14b", "qwen3.5:9b"]
}
```

#### 2.2 Chat API (`chat.py`)
```python
POST /api/chat          # Ollama 请求转发
```
**功能**：
- 解决浏览器跨域问题
- 剥离模型输出中的思考块 (`<think>...</think>`)
- 超时处理 (600秒)

#### 2.3 其他 API
```python
GET /api/pulse?phone=    # 脉诊查询
GET /api/reports         # 报告查询
GET /api/customers       # 客户查询
GET /api/memory?phone=   # 记忆查询
```

---

### 3. Agent 层 (智能逻辑核心)

#### 3.1 三层 Agent 架构

```
┌─────────────────────────────────────┐
│         Synthesis Agent             │
│    (qwen3.5:9b - 报告整合)          │
│  └─ 输入：视觉报告 + 问诊信息        │
│  └─ 输出：最终报告（按指示词格式）   │
└────────┬──────────────────────┬─────┘
         │                      │
    ┌────▼────────┐     ┌──────▼────────┐
    │ Vision Agent│     │ Inquiry Agent  │
    │ (qwen3-vl)  │     │ (deepseek-r1)  │
    └────┬────────┘     └──────┬────────┘
    舌面诊断              问诊对话
```

#### 3.2 Vision Agent (`agents/vision_agent.py`)
**模型**：qwen3-vl:8b  
**职责**：
- 舌面图像分析
- 舌诊报告生成
- 输出结构化舌诊结果和原始模型报告
- 由 `InquiryAgent` 保存到会话中间变量

**输入**：
- 舌面图片 (base64)
- 提示词

**输出**：
```json
{
  "舌形": "淡白舌",
  "舌质": "舌质淡，边有齿痕",
  "舌苔": "薄白苔",
  "诊断": "脾虚湿困",
  "建议": "健脾祛湿"
}
```

**工作流**：
```
用户上传图片
  ↓
调用 OllamaService.chat(vision_prompt)
  ↓
qwen3-vl:8b 分析
  ↓
生成舌面诊断报告
  ↓
存储为 session.vision_report / session.vision_raw_response
  ↓
传递给 Synthesis Agent
```

#### 3.3 Inquiry Agent (`agents/inquiry_agent.py`)
**模型**：deepseek-r1:14b  
**职责**：
- 多轮问诊对话
- 信息收集和提取
- 历史记录管理
- 多 Agent 工作流控制

**核心流程**：
```python
def process_message(user_input, phone, upload_image_b64=None):
    # 1. 如果有新图片，先调用 Vision Agent
    if upload_image_b64:
        ensure_vision_report(upload_image_b64)
    
    # 2. 从用户输入中提取关键信息
    extract_info(user_input, collected)
    
    # 3. 判断是否收集足够信息
    if should_generate_report(collected):
        # 信息足够，调用 Synthesis Agent 生成最终报告
        return generate_final_report()
    
    # 4. 信息不足，继续用 deepseek-r1:14b 问诊
    reply = OllamaService.chat(
        messages=history + [user_input],
        model="deepseek-r1:14b",
        temperature=0.4,
        max_tokens=200
    )
    
    # 5. 保存历史记录和 workflow_trace
    history.append({"role": "user", "content": input})
    history.append({"role": "assistant", "content": reply})
    
    return reply
```

**收集字段**：
```python
REQUIRED_FIELDS = [
    "主诉症状",    # 主要症状
    "病程时长",    # 发病多久
    "既往病史",    # 过往病史
    "饮食习惯",    # 饮食偏好
    "睡眠状况",    # 睡眠质量
    "情绪状态",    # 心理状态
]
```

**收集标准**：
- 有舌面图片且≥4个字段 → 可生成报告
- 无舌面图片且≥6个字段 → 可生成报告

#### 3.4 Synthesis Agent (`agents/synthesis_agent.py`)
**模型**：qwen3.5:9b  
**职责**：
- 整合信息
- 按照指示词生成报告
- 确保报告完整性

**输入**：
```python
{
    "vision_report": {...},        # Vision Agent 的舌面诊断
    "vision_raw_response": "...",  # qwen3-vl 原始输出报告
    "inquiry_info": {...},         # Inquiry Agent 收集的信息
    "dialog_history": [...],       # 完整对话历史
    "system_prompt": "..."         # 系统指示词
}
```

**当前整合规则**：
- 有图时：输入 `qwen3-vl:8b` 的结构化舌诊结果、原始输出报告、`deepseek-r1:14b` 的问诊对话和结构化问诊字段。
- 无图时：明确告知整理模型“用户未上传舌面/面部图像”，跳过视觉分析，仅用问诊内容生成最终报告。
- 对话历史默认传最近 20 条，避免上下文过长。

**输出**：
```markdown
## 中医四诊报告

## 1. 整体情况
...

## 2. 舌象/面象分析
...

## 3. 体质特征
...

## 4. 调理方向
...

## 5. 日常建议
...

## 6. 体质类型
...

## 7. 推荐产品
...
```

**核心逻辑**：
```python
def generate_report(vision_report, inquiry_info):
    # 1. 构建综合提示词
    prompt = f"""
    请根据以下信息生成报告：
    
    舌面诊断：{vision_report}
    问诊信息：{inquiry_info}
    
    按照指示词格式生成7部分报告...
    """
    
    # 2. 调用 qwen3.5:9b
    report = OllamaService.chat(
        messages=[{"role": "user", "content": prompt}],
        model="qwen3.5:9b"
    )
    
    # 3. 验证报告完整性
    assert all(f"## {i}" in report for i in range(1, 8))
    
    return report
```

---

### 4. 业务服务层 (`backend/services/`)

#### 4.1 OllamaService (模型调用)
**职责**：统一管理所有 Ollama 模型调用  
**设计**：
```python
class OllamaService:
    @staticmethod
    def chat(messages, image_b64=None, temperature=0.3):
        # 1. 构建请求
        payload = {
            "model": OLLAMA_MODEL,
            "messages": messages,
            "options": {"temperature": temperature}
        }
        
        # 2. 调用 Ollama
        resp = requests.post(OLLAMA_URL, json=payload)
        
        # 3. 处理响应
        raw = resp.json()["message"]["content"]
        clean = remove_thinking_blocks(raw)
        
        return clean
```

**支持的模型参数**：
- `temperature`：0.0-1.0 (低=确定，高=随机)
- `max_tokens`：生成的最大令牌数
- `top_p`：核采样参数

#### 4.2 PlatformService (平台API)
**职责**：调用第三方平台 API  
**功能**：
- 获取访问令牌
- 分页查询数据
- 错误重试

#### 4.3 MemoryService (记忆管理)
**职责**：管理本地用户记忆  
**存储格式**：
```json
{
  "users": {
    "13800138000": {
      "constitution": "气虚质",
      "last_seen": "2026-06-11 10:30:00",
      "report_history": [
        {
          "time": "2026-06-10 15:20:00",
          "constitution": "气虚质",
          "symptoms": ["疲劳", "易感冒"]
        }
      ]
    }
  }
}
```

---

### 5. 数据模型层 (`backend/models/`)

#### 5.1 InquirySession (问诊会话)
```python
@dataclass
class InquirySession:
    phone: str                  # 用户手机号
    state: str                  # 会话状态
    collected: Dict[str, str]   # 已收集的字段
    history: List[Dict]         # 对话历史
    image_b64: Optional[str]    # 上传的舌面图片
    image_hash: str             # 图片指纹，避免同图重复分析
    vision_report: Dict         # qwen3-vl 结构化舌面诊断
    vision_raw_response: str    # qwen3-vl 原始输出报告
    inquiry_result: Dict        # deepseek 问诊后的结构化字段快照
    workflow_trace: List[Dict]  # 多 Agent 中间过程记录
    turn: int                   # 对话轮次
    final_report: str          # 最终报告
```

#### 5.2 AgentState (状态常量)
```python
class AgentState:
    IDLE = "idle"              # 等待开始
    COLLECTING = "collecting"  # 收集信息中
    ANALYZING = "analyzing"    # AI分析中
    REPORT = "report"          # 报告已完成
```

---

### 6. 工具层 (`backend/utils/`)

#### 6.1 time_utils (时间处理)
- `bj_ts()` - 北京时区时间戳
- `now_str()` - 当前时间字符串

#### 6.2 crypto (加密工具)
- `decrypt()` - AES解密

#### 6.3 helpers (通用工具)
- `safe_json()` - 安全JSON解析
- `extract_info()` - 信息提取
- `mask_phone()` - 手机号脱敏

---

## 🔄 核心工作流详解

### 工作流 1：有舌面图片的完整问诊

```
┌─────────────────────────────────────────────────────┐
│1. 用户上传舌面图片                                   │
└────────────────┬────────────────────────────────────┘
                 │ POST /api/upload_image
                 ▼
┌─────────────────────────────────────────────────────┐
│2. Vision Agent 处理 (qwen3-vl:8b)                   │
│   输入：base64 图片 + 舌面诊断提示词                 │
│   输出：舌面诊断报告                                  │
└────────────────┬────────────────────────────────────┘
                 │ 中间变量：vision_report
                 ▼
┌─────────────────────────────────────────────────────┐
│3. 进入问诊对话 (Inquiry Agent - deepseek-r1:14b)   │
│   多轮对话收集 6 个字段                              │
│   (或 4 个字段 + 舌面图片)                           │
└────────────────┬────────────────────────────────────┘
                 │
         ┌───────┴──────────┐
         │                  │
    信息不足            信息足够
         │                  │
         ▼                  ▼
    继续问诊      ┌───────────────────┐
                 │4. Synthesis Agent  │
                 │   (qwen3.5:9b)     │
                 │   整合所有信息      │
                 │   生成最终报告      │
                 └─────────┬──────────┘
                           │
                           ▼
                   ┌───────────────────┐
                   │5. 输出最终报告     │
                   │  (7部分格式)      │
                   └───────────────────┘
```

### 工作流 2：无舌面图片的问诊

```
┌─────────────────────────────────────────────────────┐
│1. 用户跳过上传舌面图片，开始问诊                     │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│2. Inquiry Agent 问诊 (deepseek-r1:14b)             │
│   多轮对话收集 6 个字段                              │
│   (无舌面图片，需要 6 个字段)                        │
└────────────────┬────────────────────────────────────┘
                 │
         ┌───────┴──────────┐
         │                  │
    信息不足            信息足够
         │                  │
         ▼                  ▼
    继续问诊      ┌───────────────────┐
                 │3. Synthesis Agent  │
                 │   (qwen3.5:9b)     │
                 │   仅用问诊信息      │
                 │   生成最终报告      │
                 └─────────┬──────────┘
                           │
                           ▼
                   ┌───────────────────┐
                   │4. 输出最终报告     │
                   │  (7部分格式)      │
                   └───────────────────┘
```

---

## 🔌 接口规范

### API 请求示例

#### 1. 上传舌面图片并开始问诊
```bash
POST /api/inquiry
Content-Type: application/json

{
    "phone": "13800138000",
    "action": "upload_image",
    "image_b64": "iVBORw0KGgoAAAANS..."
}

Response:
{
    "status": "image_processed",
    "vision_report": {
        "舌质": "淡白舌",
        "舌苔": "薄白苔",
        ...
    }
}
```

#### 2. 发送问诊消息
```bash
POST /api/inquiry
Content-Type: application/json

{
    "phone": "13800138000",
    "action": "message",
    "content": "最近感觉很疲劳"
}

Response:
{
    "reply": "我理解，疲劳确实很困扰人。请问这种疲劳持续多久了？",
    "progress": {
        "filled": 2,
        "total": 6,
        "percent": 33
    }
}
```

#### 3. 生成最终报告
```bash
POST /api/inquiry
Content-Type: application/json

{
    "phone": "13800138000",
    "action": "generate_report"
}

Response:
{
    "report": "## 中医四诊报告\n\n## 1. 整体情况\n..."
}
```

---

## 📊 数据流向图

### 完整流程数据流

```
┌────────────────────┐
│  用户输入          │
│ (文本/图片)        │
└─────────┬──────────┘
          │
    ┌─────▼────────────────────┐
    │ 前端验证 (HTML5)         │
    │ ├─ 格式检查             │
    │ └─ 大小检查             │
    └─────┬────────────────────┘
          │
    ┌─────▼────────────────────┐
    │ API 路由层               │
    │ (FastAPI)                │
    └─────┬────────────────────┘
          │
     ┌────┴─────────────────────────┐
     │                              │
 ┌───▼───┐                    ┌────▼────┐
 │ 图片  │                    │ 文本    │
 └───┬───┘                    └────┬────┘
     │                             │
┌────▼─────────────────┐   ┌──────▼──────────────┐
│ Vision Agent         │   │ Inquiry Agent      │
│ (qwen3-vl:8b)        │   │ (deepseek-r1:14b)  │
│ → 舌面诊断报告        │   │ → 问诊对话           │
│ → vision_report      │   │ → history           │
│ → vision_raw_response│   │ → inquiry_result    │
└────┬─────────────────┘   └──────┬──────────────┘
     │                            │
     └────────────┬───────────────┘
                  │
          ┌───────▼────────────┐
          │ Synthesis Agent    │
          │ (qwen3.5:9b)       │
          │ → 整合所有信息      │
          │ → 生成最终报告      │
          └───────┬────────────┘
                  │
          ┌───────▼────────────┐
          │ 后端业务服务        │
          │ ├─ Memory Service   │
          │ └─ Platform API     │
          └───────┬────────────┘
                  │
          ┌───────▼────────────┐
          │ 本地存储            │
          │ └─ tcm_memory.json │
          └────────────────────┘
```

---

## 🔒 安全设计

### 数据保护
1. **电话号码脱敏**：显示时使用 `mask_phone()`
2. **加密存储**：敏感数据 AES 加密
3. **访问控制**：API 令牌验证（平台API）
4. **错误隐藏**：生产环境不暴露内部错误

### 模型安全
1. **超时控制**：Ollama 调用 600 秒超时
2. **输出清理**：剥离模型的思考块和敏感信息
3. **输入验证**：用户输入格式验证

---

## 🧪 测试策略

### 单元测试
- 每个 Service 层的函数
- 工具函数 (helpers, crypto, time_utils)
- 数据提取函数

### 集成测试
- API 端点
- Agent 工作流
- 跨 Agent 通信

### 端到端测试
- 完整的问诊流程
- 有/无舌面图片的两种场景
- 错误恢复流程

---

## 🚀 性能优化建议

### 短期优化
1. 添加缓存：相同 prompt 的模型调用结果
2. 批处理：多个请求合并处理
3. 异步处理：大语言模型调用异步化

### 中期优化
1. 模型微调：针对中医领域优化各模型
2. 量化压缩：减小模型内存占用
3. 推理优化：使用 GPU 加速

### 长期优化
1. 知识库集成：中医知识库检索增强
2. 向量数据库：语义搜索优化
3. 模型蒸馏：快速推理模型

---

## 📞 架构常见问题

**Q: 为什么不用单一大模型？**
A: 三个模型分工明确，各司其职：
- qwen3-vl:8b 视觉能力强
- deepseek-r1:14b 推理能力强
- qwen3.5:9b 文本处理快
多模型协作效率更高

**Q: 中间报告存储在哪里？**
A: 当前存储在内存 Session 中：`vision_report` 保存结构化结果，`vision_raw_response` 保存 qwen3-vl 原始输出，`workflow_trace` 保存执行轨迹。后续建议持久化到 `data/session_logs/` 或数据库。

**Q: 问诊对话是否会传给最终整理模型？**
A: 会。`SynthesisAgent` 会接收最近 20 条 `history`，并和结构化 `inquiry_result`、视觉报告一起交给 `qwen3.5:9b`。

**Q: 用户没有拍照怎么办？**
A: `InquiryAgent` 不调用 `VisionAgent`，`SynthesisAgent` 会在提示中明确“未上传图像”，最终报告仅基于问诊内容生成。

**Q: 如果模型崩溃怎么办？**
A: 实现错误恢复机制，记录中间状态，支持断点续传

**Q: 支持并行处理吗？**
A: 当前是串行处理，后续可优化为异步并行

---

**文档维护者**：架构团队  
**最后更新**：2026-06-11  
**版本**：2.0.0  
**适用范围**：蔡文姬 v2.0 及以上
