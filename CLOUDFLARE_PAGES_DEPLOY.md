# Cloudflare Pages 前端部署指南

## 🎯 概述

您的后端已成功部署到 Fly.io，现在需要将前端部署到 Cloudflare Pages 并配置正确的 API 连接。

## ✅ 当前状态

- ✅ **后端**: 已部署到 `https://zhenyan-backend.fly.dev`
- ✅ **前端配置**: 已更新为指向 Fly.io 后端
- ✅ **前端构建**: 测试通过，构建大小 53MB
- ✅ **API 连接**: 所有端点测试正常

## 🚀 部署步骤

### 1. 准备构建产物

前端已经构建完成，构建产物在 `frontend/build` 目录中：

```bash
cd frontend
ls -la build/
```

### 2. 部署到 Cloudflare Pages

#### 方法一：通过 Cloudflare Dashboard（推荐）

1. **登录 Cloudflare Dashboard**
   - 访问 https://dash.cloudflare.com/
   - 进入 "Pages" 部分

2. **创建新项目**
   - 点击 "Create a project"
   - 选择 "Upload assets"

3. **上传构建产物**
   - 将 `frontend/build` 目录中的所有文件打包为 zip
   - 或直接拖拽 build 目录中的文件到上传区域

4. **配置项目**
   - 项目名称: `zhenyan-frontend` (或您喜欢的名称)
   - 生产分支: `main`

#### 方法二：通过 Git 集成

1. **推送代码到 Git 仓库**
   ```bash
   git add .
   git commit -m "Update frontend config for Fly.io backend"
   git push origin main
   ```

2. **连接 Git 仓库**
   - 在 Cloudflare Pages 中选择 "Connect to Git"
   - 选择您的仓库

3. **配置构建设置**
   ```
   Framework preset: Create React App
   Build command: npm run build
   Build output directory: build
   Root directory: frontend
   ```

4. **环境变量**
   ```
   REACT_APP_API_URL=https://zhenyan-backend.fly.dev
   ```

### 3. 配置自定义域名（可选）

如果您有自定义域名：

1. **在 Cloudflare Pages 中添加自定义域名**
   - 进入项目设置
   - 点击 "Custom domains"
   - 添加您的域名

2. **更新前端配置**
   如果使用自定义域名，需要更新 `frontend/src/config.ts`：
   ```typescript
   if (window.location.hostname === 'your-domain.com') {
     return 'https://zhenyan-backend.fly.dev';
   }
   ```

## 🔧 环境变量配置

确保在 Cloudflare Pages 中设置以下环境变量：

```bash
# 生产环境
REACT_APP_API_URL=https://zhenyan-backend.fly.dev

# 如果需要其他配置
NODE_ENV=production
```

## 🧪 部署后测试

### 1. 自动测试

部署完成后，访问您的 Cloudflare Pages URL，然后访问：
```
https://your-app.pages.dev/integration-test.html
```

### 2. 手动测试清单

- [ ] 前端页面正常加载
- [ ] API 连接正常（检查浏览器控制台）
- [ ] 用户注册/登录功能
- [ ] 分析功能正常工作
- [ ] 数据保存和检索
- [ ] 响应式设计在移动设备上正常

### 3. 性能测试

```bash
# 使用 curl 测试 API 响应时间
curl -w "@curl-format.txt" -o /dev/null -s "https://zhenyan-backend.fly.dev/health"
```

创建 `curl-format.txt` 文件：
```
     time_namelookup:  %{time_namelookup}\n
        time_connect:  %{time_connect}\n
     time_appconnect:  %{time_appconnect}\n
    time_pretransfer:  %{time_pretransfer}\n
       time_redirect:  %{time_redirect}\n
  time_starttransfer:  %{time_starttransfer}\n
                     ----------\n
          time_total:  %{time_total}\n
```

## 🔍 故障排除

### 常见问题

1. **CORS 错误**
   - 检查后端 CORS 配置
   - 确认前端域名在后端允许列表中

2. **API 连接失败**
   - 检查网络连接
   - 验证 API URL 配置
   - 查看浏览器开发者工具的网络标签

3. **构建失败**
   - 检查 Node.js 版本兼容性
   - 清理 node_modules 并重新安装
   - 检查环境变量配置

### 调试命令

```bash
# 本地测试构建
cd frontend
npm run build
npx serve -s build

# 检查构建产物
ls -la build/
du -sh build/

# 测试 API 连接
curl -I https://zhenyan-backend.fly.dev/health
```

## 📊 监控和维护

### 1. Cloudflare Analytics

- 在 Cloudflare Pages 项目中查看访问统计
- 监控页面加载时间和错误率

### 2. 后端监控

```bash
# 查看 Fly.io 应用状态
flyctl status

# 查看实时日志
flyctl logs -f

# 查看应用指标
flyctl metrics
```

### 3. 定期检查

建议设置定期检查：
- 每日检查应用状态
- 每周检查性能指标
- 每月检查安全更新

## 🎉 完成

部署完成后，您将拥有：

- **前端**: 部署在 Cloudflare Pages 上的 React 应用
- **后端**: 部署在 Fly.io 上的 FastAPI 应用
- **数据库**: Supabase 托管的 PostgreSQL
- **AI 服务**: Google Gemini API 集成
- **邮件服务**: Gmail SMTP + Resend API

您的留学定位与选校规划系统现在已经完全云端化，可以为全球用户提供服务！

## 📞 支持

如果遇到问题：
1. 查看 `deployment_report.md` 获取详细信息
2. 使用 `integration-test.html` 进行诊断
3. 检查 Fly.io 和 Cloudflare 的日志
