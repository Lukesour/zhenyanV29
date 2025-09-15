#!/bin/bash

# 部署验证脚本
# 验证前后端集成是否正常工作

set -e

echo "🚀 开始验证部署..."
echo "=================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
BACKEND_URL="https://zhenyan-backend.fly.dev"
FRONTEND_DIR="frontend"

# 检查函数
check_command() {
    if command -v $1 &> /dev/null; then
        echo -e "${GREEN}✅ $1 已安装${NC}"
        return 0
    else
        echo -e "${RED}❌ $1 未安装${NC}"
        return 1
    fi
}

# 测试后端连接
test_backend() {
    echo -e "${BLUE}🔍 测试后端连接...${NC}"
    
    if curl -s --max-time 10 "$BACKEND_URL/health" > /dev/null; then
        echo -e "${GREEN}✅ 后端连接正常${NC}"
        
        # 获取健康状态详情
        health_status=$(curl -s "$BACKEND_URL/health" | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
        echo -e "${GREEN}   状态: $health_status${NC}"
        
        return 0
    else
        echo -e "${RED}❌ 后端连接失败${NC}"
        return 1
    fi
}

# 测试 API 端点
test_api_endpoints() {
    echo -e "${BLUE}🔍 测试 API 端点...${NC}"
    
    endpoints=(
        "/health:健康检查"
        "/health/detailed:详细健康检查"
        "/api/similar-cases?limit=3:相似案例"
        "/docs:API文档"
    )
    
    for endpoint_info in "${endpoints[@]}"; do
        IFS=':' read -r endpoint name <<< "$endpoint_info"
        
        if curl -s --max-time 10 "$BACKEND_URL$endpoint" > /dev/null; then
            echo -e "${GREEN}✅ $name ($endpoint)${NC}"
        else
            echo -e "${RED}❌ $name ($endpoint)${NC}"
        fi
    done
}

# 检查前端配置
check_frontend_config() {
    echo -e "${BLUE}🔍 检查前端配置...${NC}"
    
    if [ -f "$FRONTEND_DIR/src/config.ts" ]; then
        if grep -q "zhenyan-backend.fly.dev" "$FRONTEND_DIR/src/config.ts"; then
            echo -e "${GREEN}✅ 前端配置已更新为 Fly.io 后端${NC}"
        else
            echo -e "${YELLOW}⚠️ 前端配置可能未正确更新${NC}"
        fi
    else
        echo -e "${RED}❌ 找不到前端配置文件${NC}"
    fi
    
    if [ -f "$FRONTEND_DIR/.env.production" ]; then
        if grep -q "zhenyan-backend.fly.dev" "$FRONTEND_DIR/.env.production"; then
            echo -e "${GREEN}✅ 生产环境配置正确${NC}"
        else
            echo -e "${YELLOW}⚠️ 生产环境配置可能有问题${NC}"
        fi
    else
        echo -e "${YELLOW}⚠️ 找不到生产环境配置文件${NC}"
    fi
}

# 测试前端构建
test_frontend_build() {
    echo -e "${BLUE}🔍 测试前端构建...${NC}"
    
    if [ ! -d "$FRONTEND_DIR" ]; then
        echo -e "${RED}❌ 找不到前端目录${NC}"
        return 1
    fi
    
    cd "$FRONTEND_DIR"
    
    # 检查 node_modules
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}⚠️ 正在安装依赖...${NC}"
        if npm install; then
            echo -e "${GREEN}✅ 依赖安装成功${NC}"
        else
            echo -e "${RED}❌ 依赖安装失败${NC}"
            cd ..
            return 1
        fi
    fi
    
    # 尝试构建
    echo -e "${BLUE}   正在构建前端...${NC}"
    if npm run build > build.log 2>&1; then
        echo -e "${GREEN}✅ 前端构建成功${NC}"
        
        # 检查构建产物
        if [ -d "build" ]; then
            build_size=$(du -sh build | cut -f1)
            echo -e "${GREEN}   构建大小: $build_size${NC}"
        fi
        
        cd ..
        return 0
    else
        echo -e "${RED}❌ 前端构建失败${NC}"
        echo -e "${YELLOW}   查看 $FRONTEND_DIR/build.log 获取详细错误信息${NC}"
        cd ..
        return 1
    fi
}

# 生成部署报告
generate_report() {
    echo -e "${BLUE}📋 生成部署报告...${NC}"
    
    report_file="deployment_report.md"
    
    cat > "$report_file" << EOF
# 部署验证报告

**生成时间**: $(date)
**后端地址**: $BACKEND_URL
**前端目录**: $FRONTEND_DIR

## 验证结果

### 后端服务
- 连接状态: $(curl -s --max-time 5 "$BACKEND_URL/health" > /dev/null && echo "✅ 正常" || echo "❌ 异常")
- API 文档: $BACKEND_URL/docs

### 前端配置
- 配置文件: $([ -f "$FRONTEND_DIR/src/config.ts" ] && echo "✅ 存在" || echo "❌ 缺失")
- 生产配置: $([ -f "$FRONTEND_DIR/.env.production" ] && echo "✅ 存在" || echo "❌ 缺失")

### 构建状态
- 前端构建: $([ -d "$FRONTEND_DIR/build" ] && echo "✅ 成功" || echo "❌ 失败")

## 下一步操作

1. **部署前端到 Cloudflare Pages**:
   \`\`\`bash
   cd $FRONTEND_DIR
   npm run build
   # 将 build 目录内容上传到 Cloudflare Pages
   \`\`\`

2. **测试完整流程**:
   - 访问前端应用
   - 测试用户注册/登录
   - 测试分析功能
   - 验证数据保存

3. **监控和维护**:
   - 设置 Fly.io 应用监控
   - 配置日志收集
   - 定期检查应用状态

## 有用的命令

\`\`\`bash
# 查看后端状态
flyctl status

# 查看后端日志
flyctl logs

# 重新部署后端
flyctl deploy

# 测试 API
curl $BACKEND_URL/health
\`\`\`

EOF

    echo -e "${GREEN}✅ 报告已生成: $report_file${NC}"
}

# 主函数
main() {
    echo -e "${BLUE}检查必要工具...${NC}"
    
    # 检查必要工具
    tools_ok=true
    check_command "curl" || tools_ok=false
    check_command "node" || tools_ok=false
    check_command "npm" || tools_ok=false
    
    if [ "$tools_ok" = false ]; then
        echo -e "${RED}❌ 缺少必要工具，请先安装${NC}"
        exit 1
    fi
    
    echo ""
    
    # 执行测试
    test_backend
    echo ""
    
    test_api_endpoints
    echo ""
    
    check_frontend_config
    echo ""
    
    test_frontend_build
    echo ""
    
    generate_report
    echo ""
    
    echo -e "${GREEN}🎉 验证完成！${NC}"
    echo -e "${BLUE}📖 查看详细报告: deployment_report.md${NC}"
    echo -e "${BLUE}🌐 测试页面: frontend/public/integration-test.html${NC}"
    echo -e "${BLUE}📚 API 文档: $BACKEND_URL/docs${NC}"
}

# 运行主函数
main "$@"
