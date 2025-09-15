# Fly.io 配置文件说明

## 📁 配置文件概览

为了将您的后端部署到 Fly.io，我已经创建了以下配置文件：

### 核心配置文件

1. **`Dockerfile`** - Docker 容器配置
   - 基于 Python 3.11-slim
   - 安装依赖和应用代码
   - 使用 Gunicorn + Uvicorn 运行
   - 非 root 用户运行以提高安全性

2. **`fly.toml`** - Fly.io 应用配置
   - 应用名称：`zhenyan-backend`
   - 区域：东京 (nrt) - 适合亚洲用户
   - 内存：1GB，1个 CPU
   - 自动停止/启动机器以节省费用
   - 健康检查配置

3. **`.dockerignore`** - Docker 构建忽略文件
   - 排除不必要的文件以减小镜像大小
   - 排除测试文件、文档、前端代码等

### 部署脚本

4. **`deploy.sh`** - 一键部署脚本
   - 检查 flyctl 安装和登录状态
   - 验证必要文件存在
   - 执行部署并显示后续步骤

5. **`setup_secrets.sh`** - 环境变量设置脚本
   - 从 `config.env` 读取配置
   - 批量设置 Fly.io 环境变量
   - 自动生成 JWT 密钥

6. **`health_check.py`** - 部署验证脚本
   - 检查应用健康状态
   - 验证主要 API 端点
   - 提供详细的诊断信息

### 文档

7. **`FLY_DEPLOYMENT_GUIDE.md`** - 详细部署指南
   - 完整的部署流程
   - 域名配置
   - 监控和维护
   - 故障排除

8. **`QUICK_DEPLOY.md`** - 快速部署指南
   - 简化的部署步骤
   - 常用命令
   - 快速故障排除

### CI/CD

9. **`.github/workflows/deploy.yml`** - GitHub Actions 配置
   - 自动部署到 Fly.io
   - 部署后健康检查
   - 支持手动触发

### 代码更新

10. **`backend/requirements.txt`** - 添加了 gunicorn
11. **`backend/config/settings.py`** - 优化了环境变量加载
12. **`backend/start_production.py`** - 生产环境启动脚本

## 🚀 部署流程

### 1. 准备阶段
```bash
# 安装 flyctl
curl -L https://fly.io/install.sh | sh

# 登录 Fly.io
flyctl auth login
```

### 2. 配置环境变量
```bash
# 设置所有必需的环境变量
./setup_secrets.sh
```

### 3. 部署应用
```bash
# 一键部署
./deploy.sh
```

### 4. 验证部署
```bash
# 检查应用健康状态
python health_check.py https://your-app-name.fly.dev
```

## 🔧 必需的环境变量

在部署前，请确保您有以下配置信息：

- **SUPABASE_URL**: 您的 Supabase 项目 URL
- **SUPABASE_KEY**: Supabase 匿名密钥
- **GEMINI_API_KEY**: Google Gemini API 密钥
- **GMAIL_SENDER_EMAIL**: Gmail 邮箱地址
- **GMAIL_APP_PASSWORD**: Gmail 应用专用密码
- **HUNTER_API_KEY**: Hunter.io API 密钥

## 📱 前端配置更新

部署后端后，需要更新前端的 API 配置：

```typescript
// 更新前端项目中的 API 基础 URL
export const API_BASE_URL = 'https://your-app-name.fly.dev';
```

## 💰 成本优化

配置已优化以节省费用：

- **自动停止机器**: 空闲时自动停止
- **自动启动机器**: 有请求时自动启动
- **最小运行机器数**: 设置为 0
- **共享 CPU**: 使用成本较低的共享 CPU

## 🔍 监控和维护

```bash
# 查看应用状态
flyctl status

# 查看实时日志
flyctl logs -f

# 查看仪表板
flyctl dashboard

# 重启应用
flyctl apps restart zhenyan-backend
```

## 🛠️ 故障排除

如果遇到问题：

1. **检查环境变量**: `flyctl secrets list`
2. **查看日志**: `flyctl logs`
3. **验证健康检查**: `curl https://your-app-name.fly.dev/health`
4. **检查应用状态**: `flyctl status`

## 🔄 自动部署 (可选)

如果您使用 GitHub：

1. 在 GitHub 仓库设置中添加 `FLY_API_TOKEN` secret
2. 推送代码到 main/master 分支将自动触发部署

## 📞 获取帮助

- Fly.io 文档: https://fly.io/docs/
- Fly.io 社区: https://community.fly.io/
- 项目问题: 查看 `FLY_DEPLOYMENT_GUIDE.md` 中的故障排除部分
