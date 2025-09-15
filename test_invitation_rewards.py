#!/usr/bin/env python3
"""
测试邀请码注册奖励功能
验证新用户使用邀请码注册时能获得5次额外的AI分析机会
"""

import requests
import json
import time
import random
import string

# 配置
BASE_URL = "http://localhost:8000"

def generate_random_string(length=8):
    """生成随机字符串"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def generate_test_email():
    """生成测试邮箱"""
    return f"test_{generate_random_string()}@example.com"

def generate_test_phone():
    """生成测试手机号"""
    return f"138{random.randint(10000000, 99999999)}"

def send_verification_code(email, phone):
    """发送验证码"""
    print(f"1. 发送验证码到 {email} 和 {phone}...")
    try:
        payload = {
            "email": email,
            "phone": phone
        }
        
        response = requests.post(f"{BASE_URL}/api/auth/send-verification-code", json=payload)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("   验证码发送成功")
            return True
        else:
            print(f"   发送失败: {response.text}")
            return False
    except Exception as e:
        print(f"   错误: {e}")
        return False

def register_user_with_invitation(email, phone, verification_code, invitation_code=None):
    """注册用户（可选邀请码）"""
    print(f"2. 注册用户 {email}...")
    if invitation_code:
        print(f"   使用邀请码: {invitation_code}")
    
    try:
        payload = {
            "phone": phone,
            "email": email,
            "verification_code": verification_code,
            "invitation_code": invitation_code,
            "profile_data": {
                "undergraduate_university": "测试大学",
                "undergraduate_major": "计算机科学",
                "gpa": 3.5,
                "target_countries": ["美国"],
                "target_majors": ["计算机科学"]
            }
        }
        
        response = requests.post(f"{BASE_URL}/api/auth/register", json=payload)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            user_info = data['user_info']
            print(f"   注册成功！")
            print(f"   用户ID: {user_info['id']}")
            print(f"   剩余分析次数: {user_info['remaining_analyses']}")
            print(f"   用户邀请码: {user_info['invitation_code']}")
            return data["access_token"], user_info
        else:
            print(f"   注册失败: {response.text}")
            return None, None
    except Exception as e:
        print(f"   错误: {e}")
        return None, None

def test_invitation_rewards():
    """测试邀请码奖励功能"""
    print("=== 邀请码注册奖励功能测试 ===\n")
    
    # 测试1: 不使用邀请码注册（应该获得3次分析机会）
    print("测试1: 不使用邀请码注册")
    print("-" * 40)
    
    email1 = generate_test_email()
    phone1 = generate_test_phone()
    
    if send_verification_code(email1, phone1):
        time.sleep(2)  # 等待验证码发送
        
        # 使用固定验证码进行测试（实际环境中需要从邮箱获取）
        verification_code = "123456"
        token1, user1 = register_user_with_invitation(email1, phone1, verification_code, None)
        
        if user1:
            expected_analyses = 3
            actual_analyses = user1['remaining_analyses']
            
            print(f"\n   期望分析次数: {expected_analyses}")
            print(f"   实际分析次数: {actual_analyses}")
            
            if actual_analyses == expected_analyses:
                print("   ✅ 测试1通过：无邀请码注册获得默认3次分析机会")
            else:
                print("   ❌ 测试1失败：分析次数不符合预期")
                return False
            
            # 获取用户1的邀请码，用于测试2
            invitation_code_for_test2 = user1['invitation_code']
        else:
            print("   ❌ 测试1失败：用户注册失败")
            return False
    else:
        print("   ❌ 测试1失败：验证码发送失败")
        return False
    
    print("\n" + "="*50 + "\n")
    
    # 测试2: 使用邀请码注册（应该获得8次分析机会）
    print("测试2: 使用邀请码注册")
    print("-" * 40)
    
    email2 = generate_test_email()
    phone2 = generate_test_phone()
    
    if send_verification_code(email2, phone2):
        time.sleep(2)  # 等待验证码发送
        
        verification_code = "123456"
        token2, user2 = register_user_with_invitation(email2, phone2, verification_code, invitation_code_for_test2)
        
        if user2:
            expected_analyses = 8  # 3次默认 + 5次邀请奖励
            actual_analyses = user2['remaining_analyses']
            
            print(f"\n   期望分析次数: {expected_analyses}")
            print(f"   实际分析次数: {actual_analyses}")
            
            if actual_analyses == expected_analyses:
                print("   ✅ 测试2通过：使用邀请码注册获得8次分析机会（3次默认+5次奖励）")
            else:
                print("   ❌ 测试2失败：分析次数不符合预期")
                return False
        else:
            print("   ❌ 测试2失败：用户注册失败")
            return False
    else:
        print("   ❌ 测试2失败：验证码发送失败")
        return False
    
    print("\n" + "="*50 + "\n")
    print("🎉 所有测试通过！邀请码注册奖励功能正常工作")
    return True

def test_invalid_invitation_code():
    """测试无效邀请码"""
    print("测试3: 使用无效邀请码注册")
    print("-" * 40)
    
    email3 = generate_test_email()
    phone3 = generate_test_phone()
    
    if send_verification_code(email3, phone3):
        time.sleep(2)
        
        verification_code = "123456"
        invalid_invitation_code = "INVALID123"
        token3, user3 = register_user_with_invitation(email3, phone3, verification_code, invalid_invitation_code)
        
        if user3:
            expected_analyses = 3  # 无效邀请码应该只获得默认3次
            actual_analyses = user3['remaining_analyses']
            
            print(f"\n   期望分析次数: {expected_analyses}")
            print(f"   实际分析次数: {actual_analyses}")
            
            if actual_analyses == expected_analyses:
                print("   ✅ 测试3通过：无效邀请码注册获得默认3次分析机会")
                return True
            else:
                print("   ❌ 测试3失败：分析次数不符合预期")
                return False
        else:
            print("   ❌ 测试3失败：用户注册失败")
            return False
    else:
        print("   ❌ 测试3失败：验证码发送失败")
        return False

if __name__ == "__main__":
    print("开始测试邀请码注册奖励功能...\n")
    
    # 运行主要测试
    if test_invitation_rewards():
        # 运行额外测试
        print("\n" + "="*50 + "\n")
        if test_invalid_invitation_code():
            print("\n🎉 所有测试完成！邀请码注册奖励功能完全正常")
        else:
            print("\n❌ 无效邀请码测试失败")
    else:
        print("\n❌ 主要测试失败")
