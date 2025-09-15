# Fly.io 后端部署指南

## 概述

本指南将帮助您将留学定位与选校规划系统的后端部署到 Fly.io 平台。

## 前置要求

1. **Fly.io 账户**: 在 [fly.io](https://fly.io) 注册账户
2. **flyctl CLI**: 安装 Fly.io 命令行工具
3. **Docker**: 确保本地安装了 Docker（用于构建镜像）

## 安装 flyctl

### macOS
```bash
curl -L https://fly.io/install.sh | sh
```

### Windows
```powershell
iwr https://fly.io/install.ps1 -useb | iex
```

### Linux
```bash
curl -L https://fly.io/install.sh | sh
```

## 部署步骤

### 1. 登录 Fly.io

```bash
flyctl auth login
```

### 2. 创建应用

```bash
flyctl apps create zhenyan-backend
```

或者使用现有的 `fly.toml` 配置：

```bash
flyctl launch --no-deploy
```

### 3. 设置环境变量

您需要设置以下环境变量（这些是敏感信息，不应该放在代码中）：

```bash
# Supabase 配置
flyctl secrets set SUPABASE_URL=https://pyrtujfivpyfftgkqsbi.supabase.co
flyctl secrets set SUPABASE_KEY=your_supabase_anon_key
flyctl secrets set SUPABASE_TABLE=processed_cases

# Gemini API 配置
flyctl secrets set GEMINI_API_KEY=your_gemini_api_key

# Gmail SMTP 配置
flyctl secrets set GMAIL_SENDER_EMAIL=your-gmail-address@gmail.com
flyctl secrets set GMAIL_APP_PASSWORD=your-gmail-app-password
flyctl secrets set GMAIL_SENDER_NAME=箴言留学

# Hunter.io 邮箱验证
flyctl secrets set HUNTER_API_KEY=your_hunter_api_key

# JWT 配置
flyctl secrets set JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production
flyctl secrets set JWT_ALGORITHM=HS256
flyctl secrets set JWT_EXPIRE_HOURS=24

# 应用配置
flyctl secrets set DEBUG=False
flyctl secrets set LOG_LEVEL=INFO
```

### 4. 部署应用

使用提供的部署脚本：

```bash
./deploy.sh
```

或者手动部署：

```bash
flyctl deploy
```

### 5. 验证部署

检查应用状态：

```bash
flyctl status
```

查看应用日志：

```bash
flyctl logs
```

测试健康检查端点：

```bash
curl https://your-app-name.fly.dev/health
```

## 配置说明

### fly.toml 配置文件

- **app**: 应用名称
- **primary_region**: 主要区域（nrt = 东京，适合亚洲用户）
- **internal_port**: 应用内部端口（8000）
- **memory_mb**: 内存分配（1024MB）
- **auto_stop_machines**: 自动停止空闲机器以节省费用
- **auto_start_machines**: 有请求时自动启动机器

### Dockerfile 配置

- 基于 Python 3.11-slim 镜像
- 安装必要的系统依赖
- 使用 Gunicorn + Uvicorn 作为 WSGI 服务器
- 4 个工作进程，600秒超时
- 非 root 用户运行以提高安全性

## 域名配置

### 1. 添加自定义域名

```bash
flyctl certs add your-domain.com
```

### 2. 配置 DNS

在您的域名提供商处添加以下 DNS 记录：

```
Type: CNAME
Name: your-subdomain (或 @)
Value: your-app-name.fly.dev
```

### 3. 验证证书

```bash
flyctl certs show your-domain.com
```

## 前端配置更新

部署后端后，您需要更新前端的 API 配置：

### 1. 更新 API 基础 URL

在前端项目中找到 API 配置文件，更新为您的 Fly.io 应用 URL：

```typescript
// 例如在 src/config.ts 或类似文件中
export const API_BASE_URL = 'https://your-app-name.fly.dev';
```

### 2. 更新 CORS 配置

如果需要，在后端的 `app/main.py` 中更新 CORS 配置：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],  # 替换为您的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 监控和维护

### 1. 查看应用指标

```bash
flyctl dashboard
```

### 2. 扩展应用

增加内存：

```bash
flyctl scale memory 2048
```

增加 CPU：

```bash
flyctl scale count 2
```

### 3. 查看实时日志

```bash
flyctl logs -f
```

### 4. 重启应用

```bash
flyctl apps restart zhenyan-backend
```

## 成本优化

### 1. 自动停止机器

已在 `fly.toml` 中配置 `auto_stop_machines = true`，空闲时自动停止以节省费用。

### 2. 最小机器数量

设置 `min_machines_running = 0`，完全空闲时停止所有机器。

### 3. 监控使用情况

定期检查账单和使用情况：

```bash
flyctl dashboard
```

## 故障排除

### 1. 部署失败

查看构建日志：

```bash
flyctl logs --app zhenyan-backend
```

### 2. 应用无法启动

检查环境变量是否正确设置：

```bash
flyctl secrets list
```

### 3. 健康检查失败

检查应用日志和健康检查端点：

```bash
flyctl logs
curl https://your-app-name.fly.dev/health
```

### 4. 数据库连接问题

确保 Supabase 配置正确，检查网络连接。

## 安全建议

1. **定期更新依赖**: 保持 Python 包和基础镜像更新
2. **环境变量管理**: 使用 `flyctl secrets` 管理敏感信息
3. **访问控制**: 配置适当的 CORS 策略
4. **监控日志**: 定期检查应用日志以发现异常

## 备份和恢复

### 1. 代码备份

确保代码在 Git 仓库中有备份。

### 2. 配置备份

导出应用配置：

```bash
flyctl config show > backup-config.toml
```

### 3. 数据备份

数据存储在 Supabase 中，请参考 Supabase 的备份策略。

## 下一步

1. 测试所有 API 端点
2. 配置监控和告警
3. 设置 CI/CD 自动部署
4. 优化性能和成本

部署完成后，您的后端将在 `https://your-app-name.fly.dev` 上运行，可以处理来自 Cloudflare Pages 前端的请求。
