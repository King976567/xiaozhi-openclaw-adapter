# 小智 OpenClaw 适配器

[![GitHub](https://img.shields.io/badge/GitHub-xiaozhi--openclaw--adapter-blue?logo=github)](https://github.com/King976567/xiaozhi-openclaw-adapter)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

将小智 Server 的 LLM 请求转发到 OpenClaw Gateway，实现 OpenAI 兼容 API。

## 架构

```
小智 App → 小智 Server (NAS, ASR/TTS)
                  ↓ HTTP (OpenAI 格式)
          本适配器 (Mac mini, :8765)
                  ↓
          OpenClaw Gateway (:8080)
```

## 特性

- ✅ **代码精简**：150 行核心代码（vs 旧版 2000+ 行）
- ✅ **职责清晰**：只做协议转换，ASR/TTS 交给小智 Server
- ✅ **无需额外配置**：不需要火山引擎 API key
- ✅ **OpenAI 兼容**：标准 `/v1/chat/completions` 接口
- ✅ **易于部署**：Python + FastAPI，依赖少

## 快速开始

```bash
# 克隆仓库
git clone https://github.com/King976567/xiaozhi-openclaw-adapter.git
cd xiaozhi-openclaw-adapter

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

## 测试

```bash
# 健康检查
curl http://127.0.0.1:8765/health

# 聊天测试
curl -X POST http://127.0.0.1:8765/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "openclaw",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": false
  }'
```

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
├── CHANGELOG.md          # 更新日志
├── LICENSE               # MIT 许可证
└── README.md             # 本文档
```

## 相关项目

- [xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) - 小智 ESP32 固件（官方）
- [xiaozhi-esp32-server](https://github.com/xinnan-tech/xiaozhi-esp32-server) - 小智 Python 后端
- [OpenClaw](https://github.com/openclaw/openclaw) - AI Agent 框架

## 许可证

[MIT License](LICENSE)

## 更新日志

查看 [CHANGELOG.md](CHANGELOG.md)

## 安全配置

**重要：不要将 OpenClaw token 提交到 Git！**

### 配置步骤

1. 复制配置模板：
```bash
cp .env.example .env
```

2. 编辑 `.env` 文件，填入真实的 token：
```bash
OPENCLAW_TOKEN=your_actual_token_here
```

3. 启动 adapter 时加载环境变量：
```bash
export $(cat .env | xargs)
python3 adapter.py
```

或者使用 systemd/launchd 服务时在配置文件中设置环境变量。

### 获取 OpenClaw Token

```bash
cat ~/.openclaw/openclaw.json | jq -r '.gateway.auth.token'
```

## 使用 macOS Keychain（推荐）

凭证已存储在 macOS Keychain 中，无需手动配置 `.env` 文件。

### 启动 Adapter

```bash
./start.sh
```

脚本会自动从 Keychain 读取 `OPENCLAW_TOKEN`。

### 手动读取凭证

```bash
security find-generic-password -a openclaw -s openclaw-gateway-token -w
```

### 更新凭证

```bash
# 更新 token
security add-generic-password -a openclaw -s openclaw-gateway-token -w "new_token_here" -U
```
