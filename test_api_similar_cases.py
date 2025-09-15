#!/usr/bin/env python3
"""
测试相似案例API功能
"""

import requests
import json

def test_similar_cases_api():
    """测试相似案例API"""
    print("Testing similar cases API...")

    # API端点 - 这是一个GET端点，用于获取默认的相似案例
    url = "http://localhost:8000/api/similar-cases?limit=10"

    try:
        print(f"发送GET请求到: {url}")

        response = requests.get(url, timeout=30)

        print(f"\n响应状态码: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print(f"✅ API调用成功!")

            items = result.get('items', [])
            print(f"找到相似案例数量: {len(items)}")

            # 显示前3个案例
            for i, case in enumerate(items[:3]):
                case_data = case.get('case_data', {})
                print(f"\n案例 {i+1}:")
                print(f"  案例ID: {case.get('case_id', 'N/A')}")
                print(f"  录取学校: {case_data.get('admitted_university', 'N/A')}")
                print(f"  录取专业: {case_data.get('admitted_program', 'N/A')}")
                print(f"  本科学校: {case_data.get('undergraduate_university', 'N/A')}")
                print(f"  相似度: {case.get('similarity_score', 0):.3f}")

            return True
        else:
            print(f"❌ API调用失败")
            print(f"错误信息: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保后端服务正在运行")
        return False
    except Exception as e:
        print(f"❌ 请求失败: {str(e)}")
        return False

def test_health_check():
    """测试健康检查"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ 后端服务正在运行")
            return True
        else:
            print("❌ 后端服务状态异常")
            return False
    except:
        print("❌ 后端服务未运行")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("测试相似案例API功能")
    print("=" * 50)
    
    # 检查服务状态
    if test_health_check():
        print("\n" + "=" * 50)
        # 测试相似案例API
        api_test_passed = test_similar_cases_api()
        
        print("\n" + "=" * 50)
        print("测试结果:")
        print(f"  相似案例API: {'✅ 通过' if api_test_passed else '❌ 失败'}")
        
        if api_test_passed:
            print("\n🎉 相似案例API测试通过！新的cases表功能正常工作")
        else:
            print("\n⚠️  相似案例API测试失败")
    else:
        print("\n⚠️  请先启动后端服务: cd backend && python3 start_server.py")
