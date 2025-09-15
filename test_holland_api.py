#!/usr/bin/env python3
"""
测试霍兰德评估API的脚本
"""

import requests
import json

# API基础URL
BASE_URL = "http://localhost:8000"

def test_get_holland_data():
    """测试获取霍兰德数据"""
    print("测试获取霍兰德数据...")
    
    response = requests.get(f"{BASE_URL}/api/holland/data")
    
    if response.status_code == 200:
        data = response.json()
        print("✓ 成功获取霍兰德数据")
        print(f"  标题: {data['title']}")
        print(f"  问题总数: {sum(len(section['questions']) for section in data['sections'])}")
        return data
    else:
        print(f"✗ 获取数据失败: {response.status_code}")
        print(f"  错误信息: {response.text}")
        return None

def test_holland_assessment():
    """测试霍兰德评估提交"""
    print("\n测试霍兰德评估提交...")
    
    # 创建测试答案（48道题，每题随机给分）
    test_answers = []
    
    # 模拟一个偏向研究型(I)和艺术型(A)的用户
    # R类型题目(1,2,13,14,25,26,37,38): 给较低分数
    r_questions = [1, 2, 13, 14, 25, 26, 37, 38]
    for q_id in r_questions:
        test_answers.append({"question_id": q_id, "score": 2})
    
    # I类型题目(3,4,15,16,27,28,39,40): 给高分数
    i_questions = [3, 4, 15, 16, 27, 28, 39, 40]
    for q_id in i_questions:
        test_answers.append({"question_id": q_id, "score": 5})
    
    # A类型题目(5,6,17,18,29,30,41,42): 给高分数
    a_questions = [5, 6, 17, 18, 29, 30, 41, 42]
    for q_id in a_questions:
        test_answers.append({"question_id": q_id, "score": 4})
    
    # S类型题目(7,8,19,20,31,32,43,44): 给中等分数
    s_questions = [7, 8, 19, 20, 31, 32, 43, 44]
    for q_id in s_questions:
        test_answers.append({"question_id": q_id, "score": 3})
    
    # E类型题目(9,10,21,22,33,34,45,46): 给较低分数
    e_questions = [9, 10, 21, 22, 33, 34, 45, 46]
    for q_id in e_questions:
        test_answers.append({"question_id": q_id, "score": 2})
    
    # C类型题目(11,12,23,24,35,36,47,48): 给中等分数
    c_questions = [11, 12, 23, 24, 35, 36, 47, 48]
    for q_id in c_questions:
        test_answers.append({"question_id": q_id, "score": 3})
    
    # 提交评估
    payload = {"answers": test_answers}
    
    response = requests.post(
        f"{BASE_URL}/api/holland/assess",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✓ 评估提交成功")
        print(f"  霍兰德代码: {result['holland_code']}")
        print(f"  评估日期: {result['assessment_date']}")
        
        print("\n  各类型得分:")
        for type_score in result['type_scores']:
            print(f"    {type_score['type_code']} ({type_score['type_name']}): {type_score['score']}分 ({type_score['percentage']:.1f}%)")
        
        print("\n  前三名类型解释:")
        for i, interpretation in enumerate(result['top_three_types'], 1):
            print(f"    {i}. {interpretation['name']} - {interpretation['nickname']}")
            print(f"       特征: {interpretation['characteristics']}")
            print(f"       推荐职业: {', '.join(interpretation['typical_careers'])}")
            print()
        
        return result
    else:
        print(f"✗ 评估提交失败: {response.status_code}")
        print(f"  错误信息: {response.text}")
        return None

def test_invalid_assessment():
    """测试无效的评估提交"""
    print("\n测试无效的评估提交...")
    
    # 测试不完整的答案
    incomplete_answers = [
        {"question_id": 1, "score": 5},
        {"question_id": 2, "score": 4}
        # 缺少其他46道题
    ]
    
    payload = {"answers": incomplete_answers}
    
    response = requests.post(
        f"{BASE_URL}/api/holland/assess",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 400:
        print("✓ 正确拒绝了不完整的答案")
    else:
        print(f"✗ 应该拒绝不完整的答案，但返回了: {response.status_code}")

if __name__ == "__main__":
    print("开始测试霍兰德评估API...")
    
    # 测试获取数据
    holland_data = test_get_holland_data()
    
    if holland_data:
        # 测试正常评估
        result = test_holland_assessment()
        
        # 测试无效评估
        test_invalid_assessment()
        
        print("\n所有测试完成！")
    else:
        print("无法获取霍兰德数据，跳过其他测试")
