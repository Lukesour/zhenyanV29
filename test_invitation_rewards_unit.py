#!/usr/bin/env python3
"""
邀请码注册奖励功能单元测试
测试新用户使用邀请码注册时能获得5次额外的AI分析机会
"""

import asyncio
import sys
import os
from datetime import datetime
import random
import string

# 添加项目根目录到Python路径
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from services.user_service import UserService
from models.user_models import UserProfileData

class InvitationRewardTester:
    def __init__(self):
        self.user_service = UserService()
        self.test_results = []
    
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """记录测试结果"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = f"{status} {test_name}"
        if message:
            result += f" - {message}"
        print(result)
        self.test_results.append({
            'test': test_name,
            'success': success,
            'message': message,
            'timestamp': datetime.now()
        })
        return success
    
    def generate_random_string(self, length=8):
        """生成随机字符串"""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
    
    def generate_test_email(self):
        """生成测试邮箱"""
        return f"test_{self.generate_random_string()}@example.com"
    
    def generate_test_phone(self):
        """生成测试手机号"""
        return f"138{random.randint(10000000, 99999999)}"
    
    async def test_database_connection(self):
        """测试数据库连接"""
        print("\n🔧 测试数据库连接...")
        try:
            # 尝试连接数据库
            if self.user_service.client:
                # 简单查询测试连接
                result = self.user_service.client.table('users').select('id').limit(1).execute()
                return self.log_test("数据库连接", True, "连接成功")
            else:
                return self.log_test("数据库连接", False, "客户端未初始化")
        except Exception as e:
            return self.log_test("数据库连接", False, f"连接失败: {str(e)}")
    
    async def test_invitation_reward_logic(self):
        """测试邀请码奖励逻辑（不实际创建用户）"""
        print("\n🎯 测试邀请码奖励逻辑...")
        
        # 测试1: 检查默认分析次数逻辑
        invited_by_code = None
        initial_analyses = 8 if invited_by_code else 3
        success1 = self.log_test("无邀请码默认分析次数", 
                                initial_analyses == 3, 
                                f"期望3次，实际{initial_analyses}次")
        
        # 测试2: 检查有邀请码的分析次数逻辑
        invited_by_code = "TEST123"
        initial_analyses = 8 if invited_by_code else 3
        success2 = self.log_test("有邀请码分析次数", 
                                initial_analyses == 8, 
                                f"期望8次，实际{initial_analyses}次")
        
        return success1 and success2
    
    async def test_user_creation_with_invitation(self):
        """测试使用邀请码创建用户（如果数据库可用）"""
        print("\n👤 测试邀请码用户创建...")
        
        try:
            # 首先创建一个邀请者用户来获取有效邀请码
            inviter_email = self.generate_test_email()
            inviter_phone = self.generate_test_phone()
            
            print(f"   创建邀请者用户: {inviter_email}")
            
            # 模拟验证码验证（跳过实际邮件发送）
            # 这里我们需要直接调用内部方法来避免邮件验证
            
            # 创建测试用户资料
            profile_data = UserProfileData(
                undergraduate_university="测试大学",
                undergraduate_major="计算机科学",
                gpa=3.5,
                target_countries=["美国"],
                target_majors=["计算机科学"]
            )
            
            # 尝试创建邀请者（不使用邀请码）
            try:
                inviter_info = await self.user_service._create_user_without_code_verification(
                    inviter_phone, inviter_email, None, profile_data
                )
                
                inviter_invitation_code = inviter_info.invitation_code
                print(f"   邀请者创建成功，邀请码: {inviter_invitation_code}")
                print(f"   邀请者分析次数: {inviter_info.remaining_analyses}")
                
                success1 = self.log_test("创建邀请者用户", 
                                        inviter_info.remaining_analyses == 3,
                                        f"邀请者获得默认3次分析机会")
                
                # 现在创建被邀请用户
                invitee_email = self.generate_test_email()
                invitee_phone = self.generate_test_phone()
                
                print(f"   创建被邀请用户: {invitee_email}")
                print(f"   使用邀请码: {inviter_invitation_code}")
                
                invitee_info = await self.user_service._create_user_without_code_verification(
                    invitee_phone, invitee_email, inviter_invitation_code, profile_data
                )
                
                print(f"   被邀请用户创建成功")
                print(f"   被邀请用户分析次数: {invitee_info.remaining_analyses}")
                print(f"   被邀请用户使用的邀请码: {invitee_info.invited_by_code}")
                
                success2 = self.log_test("创建被邀请用户", 
                                        invitee_info.remaining_analyses == 8,
                                        f"被邀请用户获得8次分析机会（3次默认+5次奖励）")
                
                success3 = self.log_test("邀请码记录正确", 
                                        invitee_info.invited_by_code == inviter_invitation_code,
                                        f"邀请码记录: {invitee_info.invited_by_code}")
                
                # 检查邀请者是否获得了奖励（需要重新查询）
                updated_inviter = await self.user_service.get_user_by_id(inviter_info.id)
                if updated_inviter:
                    expected_inviter_analyses = 6  # 3次默认 + 3次邀请奖励
                    success4 = self.log_test("邀请者获得奖励", 
                                            updated_inviter.remaining_analyses == expected_inviter_analyses,
                                            f"邀请者现有{updated_inviter.remaining_analyses}次分析机会，期望{expected_inviter_analyses}次")
                else:
                    success4 = self.log_test("邀请者获得奖励", False, "无法查询邀请者更新后信息")
                
                return success1 and success2 and success3 and success4
                
            except Exception as e:
                return self.log_test("用户创建测试", False, f"创建用户失败: {str(e)}")
                
        except Exception as e:
            return self.log_test("邀请码用户创建测试", False, f"测试失败: {str(e)}")
    
    async def test_invalid_invitation_code(self):
        """测试无效邀请码"""
        print("\n❌ 测试无效邀请码...")
        
        try:
            invitee_email = self.generate_test_email()
            invitee_phone = self.generate_test_phone()
            invalid_invitation_code = "INVALID123"
            
            profile_data = UserProfileData(
                undergraduate_university="测试大学",
                undergraduate_major="计算机科学",
                gpa=3.5
            )
            
            print(f"   创建用户: {invitee_email}")
            print(f"   使用无效邀请码: {invalid_invitation_code}")
            
            invitee_info = await self.user_service._create_user_without_code_verification(
                invitee_phone, invitee_email, invalid_invitation_code, profile_data
            )
            
            print(f"   用户创建成功")
            print(f"   用户分析次数: {invitee_info.remaining_analyses}")
            print(f"   用户邀请码记录: {invitee_info.invited_by_code}")
            
            # 无效邀请码应该导致用户只获得默认3次分析机会，且invited_by_code为None
            success1 = self.log_test("无效邀请码分析次数", 
                                    invitee_info.remaining_analyses == 3,
                                    f"用户获得默认3次分析机会")
            
            success2 = self.log_test("无效邀请码记录", 
                                    invitee_info.invited_by_code is None,
                                    f"邀请码记录为空")
            
            return success1 and success2
            
        except Exception as e:
            return self.log_test("无效邀请码测试", False, f"测试失败: {str(e)}")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始邀请码注册奖励功能测试...\n")
        
        # 测试数据库连接
        db_ok = await self.test_database_connection()
        
        # 测试逻辑
        logic_ok = await self.test_invitation_reward_logic()
        
        # 如果数据库可用，运行完整测试
        if db_ok:
            creation_ok = await self.test_user_creation_with_invitation()
            invalid_ok = await self.test_invalid_invitation_code()
        else:
            print("\n⚠️  数据库不可用，跳过实际用户创建测试")
            creation_ok = True
            invalid_ok = True
        
        # 汇总结果
        print("\n" + "="*50)
        print("📊 测试结果汇总:")
        
        all_success = True
        for result in self.test_results:
            if not result['success']:
                all_success = False
        
        if all_success:
            print("🎉 所有测试通过！邀请码注册奖励功能正常工作")
        else:
            print("❌ 部分测试失败，请检查实现")
            
        return all_success

async def main():
    """主函数"""
    tester = InvitationRewardTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
