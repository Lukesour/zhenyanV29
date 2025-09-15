#!/usr/bin/env python3
"""
健康检查脚本
用于验证 Fly.io 部署是否成功
"""
import requests
import sys
import time
import json

def check_health(base_url, max_retries=5, retry_delay=10):
    """检查应用健康状态"""
    print(f"🏥 检查应用健康状态: {base_url}")
    
    for attempt in range(max_retries):
        try:
            # 基础健康检查
            response = requests.get(f"{base_url}/health", timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ 基础健康检查通过: {health_data}")
                
                # 详细健康检查
                response = requests.get(f"{base_url}/health/detailed", timeout=10)
                if response.status_code == 200:
                    detailed_health = response.json()
                    print(f"✅ 详细健康检查通过: {detailed_health}")
                    return True
                else:
                    print(f"⚠️  详细健康检查失败: {response.status_code}")
                    
            else:
                print(f"❌ 健康检查失败: HTTP {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ 连接失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            
        if attempt < max_retries - 1:
            print(f"⏳ 等待 {retry_delay} 秒后重试...")
            time.sleep(retry_delay)
    
    return False

def check_api_endpoints(base_url):
    """检查主要 API 端点"""
    print(f"\n🔍 检查 API 端点: {base_url}")
    
    endpoints = [
        "/health",
        "/health/detailed",
        "/api/holland/data",
        "/api/similar-cases?limit=5"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=10)
            if response.status_code == 200:
                print(f"✅ {endpoint}: OK")
            elif response.status_code == 401:
                print(f"🔒 {endpoint}: 需要认证 (正常)")
            elif response.status_code == 503:
                print(f"⚠️  {endpoint}: 服务不可用")
            else:
                print(f"❌ {endpoint}: HTTP {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {endpoint}: 连接失败 - {e}")

def main():
    if len(sys.argv) != 2:
        print("使用方法: python health_check.py <APP_URL>")
        print("例如: python health_check.py https://your-app-name.fly.dev")
        sys.exit(1)
    
    base_url = sys.argv[1].rstrip('/')
    
    print("🚀 Fly.io 部署健康检查")
    print("=" * 50)
    
    # 检查健康状态
    if check_health(base_url):
        print("\n✅ 应用健康检查通过！")
        
        # 检查 API 端点
        check_api_endpoints(base_url)
        
        print("\n🎉 部署验证完成！")
        print(f"📱 应用已成功部署到: {base_url}")
        print(f"📚 API 文档: {base_url}/docs")
        
    else:
        print("\n❌ 应用健康检查失败！")
        print("请检查:")
        print("1. 应用是否正确部署")
        print("2. 环境变量是否正确设置")
        print("3. 查看应用日志: flyctl logs")
        sys.exit(1)

if __name__ == "__main__":
    main()
