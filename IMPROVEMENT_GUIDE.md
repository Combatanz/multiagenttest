# 🎯 蔡文姬问诊系统改进指南

> 文档状态：历史档案。本文保留早期问答体验优化思路，当前项目事实和文档分类请优先查看 [README.md](README.md) 与 [docs/README.md](docs/README.md)。

## 核心改进方向

### ❌ 原来的问题
- AI 回复太长（经常 500+ 字）
- 一次问多个问题，不够自然
- 提示词过于复杂，AI 容易"按规则输出"而不是自然对话
- 用户体验像在填表格而不是聊天

### ✅ 改进后
- 回复控制在 100 字左右，像朋友聊天
- 每次只问 1 个问题，自然递进
- 提示词更简洁明了，重点突出
- 用户体验更温暖、更人性化

---

## 具体改进点

### 1️⃣ **简化系统提示词**

**原来：** 1000+ 字，列举了工作流程、判断标准、章节要求等

**改进后：** 300 字核心内容 + 简洁表格
```
关键改变：
✓ 不再分"三个阶段"，直接说"问诊 → 报告"
✓ "当前应该做什么"而非"可能的各种情况"
✓ 用 emoji 和列表，视觉化
✓ 产品对应表格化，降低错误风险
```

### 2️⃣ **递进式提问函数**

创建 `FIELD_ORDER` 和 `get_next_question()` 函数：

```python
FIELD_ORDER = ["主诉症状", "病程时长", "既往病史", "饮食习惯", "睡眠状况", "情绪状态"]

def get_next_question(collected: dict) -> str:
    """自动找出下一个要问的问题"""
    for field in FIELD_ORDER:
        if field not in collected:
            return questions[field]  # 返回该字段的问题
    return ""
```

**优势：**
- 问题顺序逻辑清晰
- 不容易重复问
- 可以轻松调整问诊顺序

### 3️⃣ **缩短 AI 回复**

修改调用参数：

```python
# 原来
reply = ollama_chat(msgs, temperature=0.4, max_tokens=512)

# 改进后
reply = ollama_chat(msgs, temperature=0.4, max_tokens=300)  # 更短
```

**同时在提示词中强调：**
```
5. 回复简短（100字以内最好），像朋友聊天一样
```

### 4️⃣ **简化生成报告的条件判断**

**原来：** 复杂的逻辑链
```python
# 很复杂的判断...
```

**改进后：**
```python
filled = len([f for f in FIELD_ORDER if f in session.collected])
can_report = (session.image_b64 and filled >= 4) or filled >= 6

if can_report or force_report:
    # 生成报告
```

### 5️⃣ **缩短历史上下文**

```python
# 原来：保留最近 8 条
for m in session.history[-8:]:

# 改进后：保留最近 6 条（够用但不过长）
for m in session.history[-6:]:
```

这样可以让 Ollama 响应更快。

---

## 🔧 集成步骤

### 步骤 1：复制改进代码

将 `app_improved.py` 中的内容复制到你的 `app_integrated.py`：

1. 找到这一行，**替换**：
   ```python
   AGENT_SYSTEM = """你是一位经验丰富..."""
   ```
   改成新的简化版本

2. 新增两个函数：
   ```python
   FIELD_ORDER = [...]
   def get_next_question(collected: dict) -> str:
       ...
   ```

3. 找到 `gradio_agent_chat()` 函数，**替换成** `gradio_agent_chat_improved()`

4. 在 Gradio 部分，更新回调：
   ```python
   g_send.click(fn=gradio_agent_chat_improved, inputs=[...])
   g_input.submit(fn=gradio_agent_chat_improved, inputs=[...])
   ```

### 步骤 2：调整参数（可选）

可根据你的 Ollama 模型调整：

```python
# 如果想更短的回复
max_tokens=250  # 默认 300

# 如果想更有创意的回复（更不稳定）
temperature=0.5  # 默认 0.4

# 如果想更确定的回复（更死板）
temperature=0.3  # 默认 0.4
```

---

## 📝 改进效果对比

### 聊天示例对比

#### ❌ 原来的 AI 回复
```
您好，我是中医医生蔡文姬。根据中医四诊（望诊、闻诊、问诊、切诊），
我需要了解您的基本情况。

请告诉我：
1. 您最主要的症状是什么？持续多长时间了？
2. 之前有过什么健康问题吗？
3. 您的饮食习惯如何？
...
（通常 400+ 字）
```

#### ✅ 改进后的 AI 回复
```
您好呀 😊 我是蔡文姬。
您最主要的不舒服是什么呢？
```

**区别：**
- 从 400+ 字 → 20 字
- 从正式 → 友好
- 从一次多问 → 专注一个问题

---

## 🧪 测试建议

### 测试对话流程

```
用户：头疼，一周了
AI:   怎样的疼法？胀疼还是酸疼？(✓ 自然递进)

用户：胀疼，特别是太阳穴
AI:   明白。有没有吃什么特别的东西？(✓ 继续深入)

用户：最近工作压力大，天天吃外卖
AI:   工作压力大啊，睡眠怎样？(✓ 继续递进)

...（多轮后达到 4+ 字段或 6 全）

用户：差不多了吧
AI:   好的，我现在给您出报告 → 【完整报告】
```

### 检查清单

- [ ] 每次回复 < 150 字
- [ ] 不存在一次问多个问题的情况
- [ ] 问题顺序符合逻辑
- [ ] 已答信息不重复问
- [ ] 报告格式完整（7 个部分）
- [ ] 产品推荐没有编造

---

## 🎨 可选的进一步优化

### 1. 添加"患者历史"功能
```python
# 首次见面
"您好，这是咱们第一次聊天呢 😊"

# 复诊
history = memory.get_history_text(phone)
"欢迎回来！上次您的体质是【气虚质】，这次感觉怎样？"
```

### 2. 智能问题调整
```python
# 如果用户一次说了很多，跳过已回答的问题
if "失眠" in user_input and "睡眠状况" not in collected:
    collected["睡眠状况"] = "失眠"
    # 继续问下一个
```

### 3. 动态报告生成
```python
# 不一定要等完整 6 个字段，4 个 + 图像就可以出报告
# 这样更好的用户体验
```

---

## 📞 常见问题

**Q：改了这些会不会让报告质量下降？**
A：不会。简短的问诊和详细的报告是分离的。问诊更简洁，报告反而会更精准（因为对话更自然，用户会说更真实的想法）。

**Q：还需要改动 Ollama 的参数吗？**
A：不必。Ollama 模型参数不变。改的只是 FastAPI 和 Gradio 的逻辑。

**Q：iPad 前端需要改吗？**
A：不用。前端代码完全兼容，改的都是后端问诊逻辑。

---

## 📦 完整替换文件

准备好上面的 `app_improved.py` 作为参考，合并到你的主文件即可。
