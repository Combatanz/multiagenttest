# 运行维护指南

最后更新：2026-06-24

本文档用于开发、测试和运维人员启动、验证和排查项目。

## 1. 前置条件

### 1.1 Python 依赖

建议在虚拟环境中安装依赖：

```powershell
cd G:\MultiagentTest\project
pip install -r requirements.txt
```

依赖文件：

```text
project/requirements.txt
```

### 1.2 Ollama 服务

本项目依赖本地 Ollama。

启动 Ollama：

```powershell
ollama serve
```

确认模型：

```powershell
ollama list
```

需要至少包含：

```text
qwen3-vl:8b
deepseek-r1:14b
qwen3.5:9b
```

### 1.3 平台 API 环境变量

如需使用客户、报告、脉诊查询，需要配置：

```powershell
$env:SHEWEN_APP_KEY='...'
$env:SHEWEN_APP_SECRET_ZF='...'
$env:SHEWEN_AES_KEY_B64='...'
```

示例文件：

```text
.env.example
```

## 2. 启动应用

```powershell
cd G:\MultiagentTest\project
python main.py
```

服务默认优先使用 8000 端口。如果端口被占用，当前代码会自动尝试后续端口。

访问地址：

- iPad 前端：http://localhost:8000/
- Gradio 后台：http://localhost:8000/gradio
- Ollama 自检：http://localhost:8000/api/chat/test
- 存活检查：http://localhost:8000/api/ping

## 3. 验证流程

### 3.1 语法检查

```powershell
cd G:\MultiagentTest
python -m compileall project test_tongue_features.py clear_all_cache.py extract_html.py gen_html_content.py patch_app.py
```

### 3.2 舌面功能完整性检查

Windows PowerShell 建议先设置 UTF-8 输出：

```powershell
$env:PYTHONIOENCODING='utf-8'
python test_tongue_features.py
```

预期结果：

```text
Vision Agent         PASS
Synthesis Agent      PASS
舌面测试API          PASS
Gradio UI            PASS
总体: 4/4 通过
```

### 3.3 Ollama 连通性

浏览器访问：

```text
http://localhost:8000/api/chat/test
```

或使用 PowerShell：

```powershell
Invoke-RestMethod http://localhost:8000/api/chat/test
```

### 3.4 舌面接口验证

接口：

```text
POST /api/tongue/analyze
```

请求体：

```json
{
  "image_b64": "data:image/jpeg;base64,...",
  "mode": "simple"
}
```

返回：

```json
{
  "status": "success",
  "report": "## 舌面观察报告...",
  "error": ""
}
```

## 4. 日志位置

当前运行日志可能出现在：

```text
project/server_stdout.log
project/server_stderr.log
```

这些日志不应作为正式业务数据保存。若后续进入企业化部署，建议接入统一日志系统，并按请求 ID 追踪每次模型调用。

## 5. 常见问题

### 5.1 `/api/health` 返回 404

当前有效健康检查接口是：

```text
/api/ping
```

如果外部监控系统必须使用 `/api/health`，可以新增兼容路由或修改监控配置。

### 5.2 测试脚本出现 `UnicodeEncodeError`

这是 Windows 控制台默认 GBK 编码无法打印特殊符号导致，不代表功能失败。

解决：

```powershell
$env:PYTHONIOENCODING='utf-8'
python test_tongue_features.py
```

### 5.3 舌面报告一直卡在整理中

排查顺序：

1. 查看服务日志是否出现 `[tongue] 收到舌面分析请求`。
2. 查看是否出现 `qwen3-vl:8b 返回状态=success`。
3. 查看是否出现 `qwen3.5:9b 报告长度=...`。
4. 确认 Ollama 服务未被其他请求占满。
5. 确认图片已压缩后再发送。

### 5.4 Ollama 连接失败

检查：

```powershell
ollama serve
ollama list
```

浏览器访问：

```text
http://127.0.0.1:11434/api/tags
```

### 5.5 Gradio 页面缓存异常

项目启动时会清理部分 Gradio 缓存。如仍异常，可手动运行：

```powershell
cd G:\MultiagentTest
python clear_all_cache.py
```

然后重启：

```powershell
cd G:\MultiagentTest\project
python main.py
```

## 6. 配置修改位置

| 需求 | 文件 |
|---|---|
| 修改模型名、超时、温度 | `project/config/settings.py` |
| 修改产品推荐映射 | `project/config/settings.py` |
| 修改问答必收集字段 | `project/config/settings.py` |
| 修改系统提示词 | `project/prompts/system_prompt.txt` |
| 修改问答逻辑 | `project/agents/inquiry_skills/skills.py` |
| 修改舌面视觉提示 | `project/agents/vision_agent.py` |
| 修改最终报告整理逻辑 | `project/agents/synthesis_agent.py` |
| 修改 iPad 前端 | `project/frontend/html_content.py` |
| 修改 Gradio 后台 | `project/frontend/gradio_ui.py` |

## 7. 发布前检查清单

- [ ] `python -m compileall project` 通过。
- [ ] `test_tongue_features.py` 通过。
- [ ] `/api/chat/test` 能看到目标模型。
- [ ] `/api/ping` 返回 `status=ok`。
- [ ] iPad 前端能打开。
- [ ] Gradio 后台能打开。
- [ ] 舌面测试可生成报告。
- [ ] 问答测试可连续对话。
- [ ] 整体测试有图/无图流程均可用。
- [ ] 平台 API 查询在配置密钥后可用。
- [ ] 文档更新：`README.md`、`docs/PROJECT_BRIEF.md`、`docs/DOCUMENT_REGISTER.md`。

## 8. 企业化部署建议

短期：

- 固定 Python 版本和依赖版本。
- 将 `.env` 环境变量加载流程标准化。
- 增加 `/api/health` 兼容路由。
- 将日志统一输出到 `logs/` 或接入日志系统。

中期：

- 用进程管理工具运行，例如 Windows 服务、NSSM、Supervisor 或容器。
- 将模型请求队列化，避免多个大模型请求互相阻塞。
- 将本地 JSON 记忆迁移到数据库。

长期：

- 建立环境区分：dev、test、staging、prod。
- 接入权限控制和审计日志。
- 建立自动化测试、接口文档和发布流程。

