# 快速部署指南

## 🚀 一键部署到 Fly.io

### 前置条件

1. 安装 flyctl CLI
2. 注册并登录 Fly.io 账户

### 快速开始

```bash
# 1. 安装 flyctl (macOS)
curl -L https://fly.io/install.sh | sh

# 2. 登录 Fly.io
flyctl auth login

# 3. 设置环境变量
./setup_secrets.sh

# 4. 部署应用
./deploy.sh

# 5. 验证部署
python health_check.py https://your-app-name.fly.dev
```

### 必需的环境变量

在运行 `setup_secrets.sh` 之前，请确保您有以下信息：

- **SUPABASE_URL**: Supabase 项目 URL
- **SUPABASE_KEY**: Supabase 匿名密钥
- **GEMINI_API_KEY**: Google Gemini API 密钥
- **GMAIL_SENDER_EMAIL**: Gmail 邮箱地址
- **GMAIL_APP_PASSWORD**: Gmail 应用专用密码
- **HUNTER_API_KEY**: Hunter.io API 密钥

### 部署后配置

1. **更新前端 API 地址**
   ```typescript
   // 在前端项目中更新 API 基础 URL
   export const API_BASE_URL = 'https://your-app-name.fly.dev';
   ```

2. **配置自定义域名**（可选）
   ```bash
   flyctl certs add your-domain.com
   ```

3. **监控应用**
   ```bash
   flyctl status
   flyctl logs
   flyctl dashboard
   ```

### 常用命令

```bash
# 查看应用状态
flyctl status

# 查看日志
flyctl logs -f

# 重启应用
flyctl apps restart

# 扩展资源
flyctl scale memory 2048
flyctl scale count 2

# 查看环境变量
flyctl secrets list

# 设置新的环境变量
flyctl secrets set KEY=value
```

### 故障排除

如果部署失败，请检查：

1. 环境变量是否正确设置
2. 查看构建日志：`flyctl logs`
3. 验证健康检查端点：`curl https://your-app-name.fly.dev/health`

### 成本优化

- 应用配置了自动停止/启动机器以节省费用
- 空闲时自动停止，有请求时自动启动
- 监控使用情况：`flyctl dashboard`
