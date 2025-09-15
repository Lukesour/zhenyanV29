#!/usr/bin/env python3
"""
前后端集成测试脚本
测试前端配置是否正确指向 Fly.io 后端
"""

import requests
import json
import time
from typing import Dict, Any

# 测试配置
BACKEND_URL = "https://zhenyan-backend.fly.dev"
FRONTEND_CONFIG_CHECK = True

def test_backend_health():
    """测试后端健康状态"""
    print("🏥 测试后端健康状态...")
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=10)
        if response.status_code == 200:
            print("✅ 后端健康检查通过")
            return True
        else:
            print(f"❌ 后端健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 后端连接失败: {e}")
        return False

def test_cors_configuration():
    """测试 CORS 配置"""
    print("🌐 测试 CORS 配置...")
    try:
        # 模拟前端请求
        headers = {
            'Origin': 'https://zhenyan.asia',
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'Content-Type,Authorization'
        }
        response = requests.options(f"{BACKEND_URL}/api/analyze", headers=headers, timeout=10)
        
        if response.status_code in [200, 204]:
            cors_headers = response.headers
            if 'Access-Control-Allow-Origin' in cors_headers:
                print("✅ CORS 配置正常")
                return True
            else:
                print("⚠️ CORS 配置可能有问题")
                return False
        else:
            print(f"❌ CORS 预检请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ CORS 测试失败: {e}")
        return False

def test_api_endpoints():
    """测试主要 API 端点"""
    print("🔍 测试主要 API 端点...")
    
    endpoints = [
        ("/health", "GET"),
        ("/health/detailed", "GET"),
        ("/api/similar-cases", "GET"),
        ("/docs", "GET")
    ]
    
    results = {}
    for endpoint, method in endpoints:
        try:
            url = f"{BACKEND_URL}{endpoint}"
            if method == "GET":
                response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ {endpoint}: OK")
                results[endpoint] = True
            else:
                print(f"❌ {endpoint}: {response.status_code}")
                results[endpoint] = False
                
        except Exception as e:
            print(f"❌ {endpoint}: 连接失败 - {e}")
            results[endpoint] = False
    
    return results

def test_analysis_flow():
    """测试分析流程（模拟前端请求）"""
    print("📊 测试分析流程...")
    
    # 模拟用户数据
    test_data = {
        "undergraduate_university": "北京大学",
        "undergraduate_major": "计算机科学与技术",
        "gpa": 3.8,
        "gpa_scale": "4.0",
        "graduation_year": 2024,
        "language_test_type": "TOEFL",
        "language_total_score": 105,
        "target_countries": ["美国"],
        "target_majors": ["计算机科学"],
        "target_degree_type": "硕士"
    }
    
    try:
        # 启动分析任务
        response = requests.post(
            f"{BACKEND_URL}/api/analyze",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        if response.status_code == 200:
            task_data = response.json()
            task_id = task_data.get('task_id')
            print(f"✅ 分析任务启动成功: {task_id}")
            
            # 查询任务状态
            status_response = requests.get(
                f"{BACKEND_URL}/api/analyze/{task_id}",
                timeout=10
            )
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                print(f"✅ 任务状态查询成功: {status_data.get('status')}")
                return True
            else:
                print(f"❌ 任务状态查询失败: {status_response.status_code}")
                return False
                
        else:
            print(f"❌ 分析任务启动失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 分析流程测试失败: {e}")
        return False

def check_frontend_config():
    """检查前端配置文件"""
    print("⚙️ 检查前端配置...")
    
    try:
        with open('frontend/src/config.ts', 'r', encoding='utf-8') as f:
            config_content = f.read()
            
        if 'zhenyan-backend.fly.dev' in config_content:
            print("✅ 前端配置已更新为 Fly.io 后端")
            return True
        else:
            print("⚠️ 前端配置可能未正确更新")
            return False
            
    except Exception as e:
        print(f"❌ 无法读取前端配置: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始前后端集成测试")
    print("=" * 50)
    
    results = {}
    
    # 1. 检查前端配置
    if FRONTEND_CONFIG_CHECK:
        results['frontend_config'] = check_frontend_config()
    
    # 2. 测试后端健康状态
    results['backend_health'] = test_backend_health()
    
    # 3. 测试 CORS 配置
    results['cors_config'] = test_cors_configuration()
    
    # 4. 测试 API 端点
    api_results = test_api_endpoints()
    results['api_endpoints'] = all(api_results.values())
    
    # 5. 测试分析流程
    results['analysis_flow'] = test_analysis_flow()
    
    # 总结结果
    print("\n" + "=" * 50)
    print("📋 测试结果总结:")
    
    for test_name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 所有测试通过！前后端集成配置正确。")
        print(f"🌐 后端地址: {BACKEND_URL}")
        print(f"📚 API 文档: {BACKEND_URL}/docs")
    else:
        print("\n⚠️ 部分测试失败，请检查配置。")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
