#!/bin/bash

# 手动设置 Fly.io 环境变量脚本
# 账户验证完成后使用

set -e

echo "🔐 手动设置 Fly.io 环境变量..."

# 设置 PATH
export FLYCTL_INSTALL="/Users/suan/.fly"
export PATH="$FLYCTL_INSTALL/bin:$PATH"

# 检查是否已登录
if ! flyctl auth whoami &> /dev/null; then
    echo "❌ 请先登录 Fly.io"
    echo "登录命令: flyctl auth login"
    exit 1
fi

echo "🔧 开始设置环境变量..."

# Supabase 配置
echo "📊 设置 Supabase 配置..."
flyctl secrets set SUPABASE_URL="https://pyrtujfivpyfftgkqsbi.supabase.co"
flyctl secrets set SUPABASE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB5cnR1amZpdnB5ZmZ0Z2txc2JpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTUzMzAzNjksImV4cCI6MjA3MDkwNjM2OX0.HLPXm0EgIR_Ul5b1qxkKJ4yi-Xh39VsBAGgPC6-LA2M"
flyctl secrets set SUPABASE_TABLE="cases"

# Gemini API 配置
echo "🤖 设置 Gemini API 配置..."
flyctl secrets set GEMINI_API_KEY="AIzaSyCoFTfqOUr9K8Lg4v-mSR_Ou63YqQyv-r0"

# Gmail SMTP 配置
echo "📧 设置 Gmail SMTP 配置..."
flyctl secrets set GMAIL_SENDER_EMAIL="h133239238@gmail.com"
flyctl secrets set GMAIL_APP_PASSWORD="uvswiivucuqffyvg"
flyctl secrets set GMAIL_SENDER_NAME="箴言留学"

# Resend API 配置
echo "📨 设置 Resend API 配置..."
flyctl secrets set RESEND_API_KEY="re_Qx1VatVG_5uRFYsDYdBSqaS8ho8F9HSYh"
flyctl secrets set RESEND_FROM_DOMAIN="zhenyan.asia"
flyctl secrets set EMAIL_SEND_METHOD="api"

# Hunter.io 配置
echo "🔍 设置 Hunter.io 配置..."
flyctl secrets set HUNTER_API_KEY="608d4319bc561f47a3ee6445ab1d3c3b54fddb08"

# JWT 配置
echo "🔑 设置 JWT 配置..."
flyctl secrets set JWT_SECRET_KEY="BugYQ0nGxf7NRdZDSXjdjPeVHBFDf9qvg1_Jtk-n1TCJSNI_pIEehNYXTVIsB1LwCiiiKhlGImBNQ03LA7r46w"
flyctl secrets set JWT_ALGORITHM="HS256"
flyctl secrets set JWT_EXPIRE_HOURS="24"

# 应用配置
echo "⚙️  设置应用配置..."
flyctl secrets set DEBUG="False"
flyctl secrets set LOG_LEVEL="INFO"

echo ""
echo "✅ 环境变量设置完成！"
echo ""
echo "📋 查看已设置的环境变量:"
flyctl secrets list

echo ""
echo "🚀 现在可以部署应用了:"
echo "   flyctl deploy"
