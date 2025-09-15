#!/usr/bin/env python3
"""
调试分析次数消耗问题
检查为什么分析一次会消耗两次AI分析次数
"""

import asyncio
import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

def debug_analysis_consumption():
    """调试分析消耗逻辑"""
    print("🔍 调试分析次数消耗问题")
    print("="*50)
    
    # 模拟用户分析前的状态
    print("\n📊 模拟分析消耗流程:")
    print("-" * 30)
    
    # 假设用户有5次分析机会
    user_remaining_analyses = 5
    print(f"1. 用户当前分析次数: {user_remaining_analyses}")
    
    # 模拟 /api/analyze 端点的逻辑
    print("\n2. 执行 /api/analyze 端点逻辑:")
    
    # 检查分析次数
    if user_remaining_analyses <= 0:
        print("   ❌ 分析次数不足，请求被拒绝")
        return
    else:
        print(f"   ✅ 分析次数检查通过，当前剩余: {user_remaining_analyses}")
    
    # 消耗一次分析机会 (consume_analysis_chance)
    print("\n3. 调用 consume_analysis_chance:")
    user_remaining_analyses -= 1  # 模拟数据库更新
    print(f"   📉 消耗1次分析机会，剩余: {user_remaining_analyses}")
    
    # 返回给前端的剩余次数
    returned_remaining = user_remaining_analyses
    print(f"\n4. 返回给前端的剩余次数: {returned_remaining}")
    
    # 检查是否有其他地方可能消耗分析次数
    print("\n🔍 检查可能的重复消耗点:")
    print("-" * 30)
    
    potential_issues = [
        "❓ process_analysis_task 函数是否消耗分析次数？",
        "❓ update_analysis_result 方法是否消耗分析次数？", 
        "❓ 前端是否多次调用分析接口？",
        "❓ 数据库事务是否有问题？",
        "❓ 缓存或状态管理是否有问题？"
    ]
    
    for issue in potential_issues:
        print(f"   {issue}")
    
    print("\n💡 建议的调试步骤:")
    print("-" * 30)
    print("1. 检查日志中 'consume_analysis_chance' 的调用次数")
    print("2. 检查数据库中 remaining_analyses 的变化记录")
    print("3. 检查前端是否有重复请求")
    print("4. 检查是否有并发请求导致的竞态条件")
    
    return True

def check_code_logic():
    """检查代码逻辑"""
    print("\n🔧 检查代码逻辑:")
    print("="*50)
    
    print("\n📝 /api/analyze 端点流程:")
    print("1. 检查用户分析次数 (current_user.remaining_analyses)")
    print("2. 验证输入参数")
    print("3. 检查分析服务可用性")
    print("4. 调用 consume_analysis_chance(current_user.id) ← 唯一消耗点")
    print("5. 生成任务ID")
    print("6. 创建任务记录")
    print("7. 记录用户分析 (record_analysis)")
    print("8. 启动后台任务 (process_analysis_task)")
    print("9. 返回响应")
    
    print("\n📝 process_analysis_task 流程:")
    print("1. 更新任务状态为 'processing'")
    print("2. 调用分析服务生成报告")
    print("3. 更新任务状态为 'completed' 或 'failed'")
    print("4. 调用 update_analysis_result ← 不消耗分析次数")
    
    print("\n✅ 结论: 从代码逻辑看，只有一个消耗点")
    print("   如果出现消耗两次的情况，可能原因:")
    print("   - 前端重复请求")
    print("   - 网络重试机制")
    print("   - 并发请求")
    print("   - 数据库事务问题")

def create_monitoring_suggestions():
    """创建监控建议"""
    print("\n📊 监控建议:")
    print("="*50)
    
    monitoring_code = '''
# 在 consume_analysis_chance 方法中添加详细日志
logger.info(f"[ANALYSIS_CONSUMPTION] 用户 {user_id} 开始消耗分析机会")
logger.info(f"[ANALYSIS_CONSUMPTION] 消耗前剩余次数: {remaining}")
logger.info(f"[ANALYSIS_CONSUMPTION] 消耗后剩余次数: {remaining - 1}")

# 在 /api/analyze 端点添加请求追踪
logger.info(f"[ANALYSIS_REQUEST] 用户 {current_user.id} 发起分析请求")
logger.info(f"[ANALYSIS_REQUEST] 请求前剩余次数: {current_user.remaining_analyses}")
'''
    
    print("建议添加以下监控代码:")
    print(monitoring_code)
    
    print("\n🔍 日志查询命令:")
    print("grep 'ANALYSIS_CONSUMPTION' /path/to/logs/app.log")
    print("grep 'ANALYSIS_REQUEST' /path/to/logs/app.log")

def main():
    """主函数"""
    print("🚀 开始调试分析次数消耗问题...\n")
    
    debug_analysis_consumption()
    check_code_logic()
    create_monitoring_suggestions()
    
    print("\n" + "="*60)
    print("🎯 总结:")
    print("1. 代码逻辑上只有一个分析次数消耗点")
    print("2. 如果出现消耗两次的情况，需要检查:")
    print("   - 前端是否重复请求")
    print("   - 网络层是否有重试")
    print("   - 是否有并发请求")
    print("3. 建议添加详细的日志监控来定位问题")
    print("\n💡 下一步: 添加监控日志并观察实际运行情况")

if __name__ == "__main__":
    main()
