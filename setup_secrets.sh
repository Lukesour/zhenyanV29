#!/bin/bash

# Fly.io 环境变量设置脚本
# 使用方法: ./setup_secrets.sh

set -e

echo "🔐 设置 Fly.io 环境变量..."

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

# 检查是否存在 config.env 文件
if [ -f "backend/config.env" ]; then
    echo "📁 发现 config.env 文件，将从中读取配置..."
    source backend/config.env
else
    echo "⚠️  未发现 config.env 文件，请手动输入配置..."
fi

# 设置环境变量的函数
set_secret() {
    local key=$1
    local value=$2
    local description=$3
    
    if [ -n "$value" ]; then
        echo "设置 $key..."
        flyctl secrets set "$key=$value"
    else
        echo "⚠️  跳过 $key (值为空)"
        echo "   $description"
        echo "   手动设置: flyctl secrets set $key=your_value"
    fi
}

echo ""
echo "🔧 开始设置环境变量..."

# Supabase 配置
echo "📊 设置 Supabase 配置..."
set_secret "SUPABASE_URL" "$SUPABASE_URL" "Supabase 项目 URL"
set_secret "SUPABASE_KEY" "$SUPABASE_KEY" "Supabase 匿名密钥"
set_secret "SUPABASE_TABLE" "$SUPABASE_TABLE" "Supabase 表名"

# Gemini API 配置
echo "🤖 设置 Gemini API 配置..."
set_secret "GEMINI_API_KEY" "$GEMINI_API_KEY" "Google Gemini API 密钥"

# Gmail SMTP 配置
echo "📧 设置 Gmail SMTP 配置..."
set_secret "GMAIL_SENDER_EMAIL" "$GMAIL_SENDER_EMAIL" "Gmail 发送邮箱"
set_secret "GMAIL_APP_PASSWORD" "$GMAIL_APP_PASSWORD" "Gmail 应用专用密码"
set_secret "GMAIL_SENDER_NAME" "$GMAIL_SENDER_NAME" "邮件发送者名称"

# Hunter.io 配置
echo "🔍 设置 Hunter.io 配置..."
set_secret "HUNTER_API_KEY" "$HUNTER_API_KEY" "Hunter.io API 密钥"

# JWT 配置
echo "🔑 设置 JWT 配置..."
if [ -n "$JWT_SECRET_KEY" ]; then
    set_secret "JWT_SECRET_KEY" "$JWT_SECRET_KEY" "JWT 密钥"
else
    # 生成随机 JWT 密钥
    JWT_SECRET_KEY=$(openssl rand -hex 32)
    echo "生成随机 JWT 密钥..."
    set_secret "JWT_SECRET_KEY" "$JWT_SECRET_KEY" "JWT 密钥"
fi

set_secret "JWT_ALGORITHM" "${JWT_ALGORITHM:-HS256}" "JWT 算法"
set_secret "JWT_EXPIRE_HOURS" "${JWT_EXPIRE_HOURS:-24}" "JWT 过期时间（小时）"

# 应用配置
echo "⚙️  设置应用配置..."
set_secret "DEBUG" "False" "调试模式"
set_secret "LOG_LEVEL" "INFO" "日志级别"

echo ""
echo "✅ 环境变量设置完成！"
echo ""
echo "📋 查看已设置的环境变量:"
flyctl secrets list

echo ""
echo "🚀 现在可以部署应用了:"
echo "   ./deploy.sh"
echo ""
echo "🔧 如需手动设置其他环境变量:"
echo "   flyctl secrets set VARIABLE_NAME=value"
