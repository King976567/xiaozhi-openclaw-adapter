#!/bin/bash
# 小智 Adapter 启动脚本

cd "$(dirname "$0")"

# 从 Keychain 加载凭证
export OPENCLAW_TOKEN=$(security find-generic-password -a openclaw -s openclaw-gateway-token -w 2>/dev/null)

if [ -z "$OPENCLAW_TOKEN" ]; then
    echo "❌ 错误: 无法从 Keychain 读取 OPENCLAW_TOKEN"
    exit 1
fi

echo "✅ 已从 Keychain 加载凭证"

# 激活虚拟环境
source .venv/bin/activate

# 启动 adapter
python3 adapter.py
