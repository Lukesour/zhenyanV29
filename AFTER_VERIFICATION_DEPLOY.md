# 账户验证后部署指南

## 🔐 当前状态

您的 Fly.io 账户需要验证。请完成以下步骤：

### 1. 完成账户验证

1. 访问 https://fly.io/high-risk-unlock
2. 按照页面提示完成身份验证
3. 等待审核通过（通常几分钟到几小时）

### 2. 验证完成后的部署步骤

一旦您的账户验证通过，请按照以下步骤完成部署：

#### 步骤 1: 创建应用

```bash
# 设置 PATH
export FLYCTL_INSTALL="/Users/suan/.fly"
export PATH="$FLYCTL_INSTALL/bin:$PATH"

# 创建应用（使用现有配置）
flyctl launch --no-deploy
```

当提示时：
- "Would you like to copy its configuration to the new app?" → 选择 **Yes**
- "Do you want to tweak these settings before proceeding?" → 选择 **No**

#### 步骤 2: 设置环境变量

```bash
# 运行环境变量设置脚本
./manual_setup_secrets.sh
```

#### 步骤 3: 部署应用

```bash
# 部署到 Fly.io
flyctl deploy
```

#### 步骤 4: 验证部署

```bash
# 检查应用状态
flyctl status

# 查看日志
flyctl logs

# 运行健康检查
python health_check.py https://zhenyan-backend.fly.dev
```

## 🔧 手动步骤（如果脚本失败）

如果自动脚本失败，您可以手动执行：

### 创建应用
```bash
flyctl apps create zhenyan-backend --org personal
```

### 手动设置环境变量
```bash
flyctl secrets set SUPABASE_URL="https://pyrtujfivpyfftgkqsbi.supabase.co"
flyctl secrets set SUPABASE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB5cnR1amZpdnB5ZmZ0Z2txc2JpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTUzMzAzNjksImV4cCI6MjA3MDkwNjM2OX0.HLPXm0EgIR_Ul5b1qxkKJ4yi-Xh39VsBAGgPC6-LA2M"
flyctl secrets set SUPABASE_TABLE="cases"
flyctl secrets set GEMINI_API_KEY="AIzaSyCoFTfqOUr9K8Lg4v-mSR_Ou63YqQyv-r0"
flyctl secrets set GMAIL_SENDER_EMAIL="h133239238@gmail.com"
flyctl secrets set GMAIL_APP_PASSWORD="uvswiivucuqffyvg"
flyctl secrets set GMAIL_SENDER_NAME="箴言留学"
flyctl secrets set RESEND_API_KEY="re_Qx1VatVG_5uRFYsDYdBSqaS8ho8F9HSYh"
flyctl secrets set RESEND_FROM_DOMAIN="zhenyan.asia"
flyctl secrets set EMAIL_SEND_METHOD="api"
flyctl secrets set HUNTER_API_KEY="608d4319bc561f47a3ee6445ab1d3c3b54fddb08"
flyctl secrets set JWT_SECRET_KEY="BugYQ0nGxf7NRdZDSXjdjPeVHBFDf9qvg1_Jtk-n1TCJSNI_pIEehNYXTVIsB1LwCiiiKhlGImBNQ03LA7r46w"
flyctl secrets set JWT_ALGORITHM="HS256"
flyctl secrets set JWT_EXPIRE_HOURS="24"
flyctl secrets set DEBUG="False"
flyctl secrets set LOG_LEVEL="INFO"
```

### 部署应用
```bash
flyctl deploy
```

## 📱 部署成功后的前端配置

部署成功后，您需要更新前端的 API 配置：

1. 在前端项目中找到 API 配置文件
2. 更新 API 基础 URL：
   ```typescript
   export const API_BASE_URL = 'https://zhenyan-backend.fly.dev';
   ```
3. 重新构建和部署前端

## 🔍 验证部署

部署完成后，访问以下 URL 验证：

- **健康检查**: https://zhenyan-backend.fly.dev/health
- **API 文档**: https://zhenyan-backend.fly.dev/docs
- **详细健康检查**: https://zhenyan-backend.fly.dev/health/detailed

## 📞 如需帮助

如果在验证或部署过程中遇到问题：

1. 查看 Fly.io 日志：`flyctl logs`
2. 检查应用状态：`flyctl status`
3. 运行健康检查脚本：`python health_check.py https://zhenyan-backend.fly.dev`

## 🎉 部署完成后

一旦部署成功，您的后端将运行在：
- **主 URL**: https://zhenyan-backend.fly.dev
- **API 文档**: https://zhenyan-backend.fly.dev/docs

记得更新前端配置以指向新的后端 URL！
