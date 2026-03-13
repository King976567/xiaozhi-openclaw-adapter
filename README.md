# 小智 OpenClaw 适配器

将小智 Server 的 LLM 请求转发到 OpenClaw Gateway，实现 OpenAI 兼容 API。

## 架构

```
小智 App → 小智 Server (NAS, ASR/TTS)
                  ↓ HTTP (OpenAI 格式)
          本适配器 (Mac mini, :8765)
                  ↓
          OpenClaw Gateway (:8080)
```

## 快速开始

```bash
# 安装依赖
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 启动
python3 adapter.py
```

## 配置

`config.yaml`:

```yaml
openclaw:
  base_url: "http://127.0.0.1:8080"
  agent: "main"
  model: null  # 可选，指定模型

server:
  host: "0.0.0.0"
  port: 8765
```

## 小智 Server 配置

在 NAS 上的小智 Server 配置文件 `config.yaml` 中：

```yaml
selected_module:
  LLM: OpenClawLLM

LLM:
  OpenClawLLM:
    type: openai
    base_url: http://192.168.2.11:8765/v1  # Mac mini IP
    model_name: openclaw
    api_key: dummy
```

## API 端点

- `POST /v1/chat/completions` — OpenAI 兼容聊天接口
- `GET /v1/models` — 列出可用模型
- `GET /health` — 健康检查

## 开机自启（可选）

创建 `~/Library/LaunchAgents/com.xiaozhi.adapter.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.xiaozhi.adapter</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Users/leon/Projects/xiaozhi-adapter/.venv/bin/python3</string>
        <string>/Users/leon/Projects/xiaozhi-adapter/adapter.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/Users/leon/Projects/xiaozhi-adapter</string>
    <key>KeepAlive</key>
    <true/>
    <key>RunAtLoad</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/leon/Projects/xiaozhi-adapter/logs/stdout.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/leon/Projects/xiaozhi-adapter/logs/stderr.log</string>
</dict>
</plist>
```

加载：

```bash
mkdir -p logs
launchctl load ~/Library/LaunchAgents/com.xiaozhi.adapter.plist
```

## 项目结构

```
xiaozhi-adapter/
├── adapter.py            # OpenAI 兼容 API 实现
├── config.py             # 配置加载
├── config.yaml           # 配置文件
├── logger_setup.py       # 日志配置
├── requirements.txt      # Python 依赖
└── README.md             # 本文档
```

## 优势

- **代码简洁**：150 行核心代码（vs 旧版 2000+ 行）
- **职责清晰**：只做协议转换，ASR/TTS 交给小智 Server
- **无需额外配置**：不需要火山引擎 API key
- **复用功能**：可以使用小智 Server 的 MCP、声纹识别、知识库等功能
