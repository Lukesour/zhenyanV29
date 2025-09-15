#!/bin/bash

# Fly.io 部署脚本
# 使用方法: ./deploy.sh

set -e

echo "🚀 开始部署到 Fly.io..."

# 检查是否安装了 flyctl
if ! command -v flyctl &> /dev/null; then
    echo "❌ flyctl 未安装，请先安装 flyctl"
    echo "安装命令: curl -L https://fly.io/install.sh | sh"
    exit 1
fi

# 检查是否已登录
if ! flyctl auth whoami &> /dev/null; then
    echo "❌ 请先登录 Fly.io"
    echo "登录命令: flyctl auth login"
    exit 1
fi

# 检查必要文件是否存在
if [ ! -f "Dockerfile" ]; then
    echo "❌ Dockerfile 不存在"
    exit 1
fi

if [ ! -f "fly.toml" ]; then
    echo "❌ fly.toml 不存在"
    exit 1
fi

# 检查环境变量配置
if [ ! -f "backend/config.env" ]; then
    echo "⚠️  警告: backend/config.env 不存在，请确保已在 Fly.io 中设置环境变量"
    echo "设置环境变量命令: flyctl secrets set VARIABLE_NAME=value"
fi

echo "📦 构建和部署应用..."

# 部署到 Fly.io
flyctl deploy

echo "✅ 部署完成！"
echo ""
echo "🔗 应用链接:"
flyctl status
echo ""
echo "📊 查看日志:"
echo "flyctl logs"
echo ""
echo "🔧 设置环境变量 (如果还没有设置):"
echo "flyctl secrets set SUPABASE_URL=your_supabase_url"
echo "flyctl secrets set SUPABASE_KEY=your_supabase_key"
echo "flyctl secrets set GEMINI_API_KEY=your_gemini_api_key"
echo "flyctl secrets set GMAIL_SENDER_EMAIL=your_gmail"
echo "flyctl secrets set GMAIL_APP_PASSWORD=your_gmail_password"
echo "flyctl secrets set HUNTER_API_KEY=your_hunter_api_key"
echo "flyctl secrets set JWT_SECRET_KEY=your_jwt_secret"
