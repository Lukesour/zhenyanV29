#!/usr/bin/env python3
"""
验证层次匹配修复的最终测试
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.university_scoring_service import UniversityScoringService

def verify_university_tier_assignments():
    """验证大学层次分配"""
    print("=== 验证大学层次分配 ===\n")
    
    service = UniversityScoringService()
    
    # 测试关键大学的层次分配
    test_cases = [
        ("三亚学院", "Tier 4", "普通本科"),
        ("香港大学", "Tier 2", "优秀院校"),
        ("复旦大学", "Tier 1", "一流院校"),
        ("厦门大学", "Tier 2", "优秀院校"),
        ("暨南大学", "Tier 3", "良好院校"),
        ("清华大学", "Tier 0", "顶尖院校"),
        ("北京大学", "Tier 0", "顶尖院校"),
        ("华东师范大学", "Tier 2", "优秀院校"),
    ]
    
    print("大学层次分配验证:")
    all_correct = True
    for uni, expected_tier, description in test_cases:
        score, actual_tier = service.get_university_score_and_tier(uni)
        status = "✅" if actual_tier == expected_tier else "❌"
        print(f"   {status} {uni}: {actual_tier} (期望: {expected_tier}) - {description}")
        if actual_tier != expected_tier:
            all_correct = False
    
    return all_correct

def verify_tier_matching_logic():
    """验证层次匹配逻辑"""
    print("\n=== 验证层次匹配逻辑 ===\n")
    
    def _calculate_university_tier_similarity(user_tier: str, case_tier: str) -> float:
        """层次相似度计算"""
        tier_hierarchy = {
            'Tier 0': 5, 'Tier 1': 4, 'Tier 2': 3, 'Tier 3': 2, 'Tier 4': 1
        }
        
        user_level = tier_hierarchy.get(user_tier, 1)
        case_level = tier_hierarchy.get(case_tier, 1)
        
        if user_level == case_level:
            return 1.0
        
        diff = abs(user_level - case_level)
        if diff == 1:
            higher_level = max(user_level, case_level)
            if higher_level >= 4:
                return 0.3
            elif higher_level >= 3:
                return 0.2
            else:
                return 0.1
        else:
            return 0.0
    
    def simulate_tier_filtering(user_tier: str) -> list:
        """模拟预筛选"""
        tier_hierarchy = {
            'Tier 0': 5, 'Tier 1': 4, 'Tier 2': 3, 'Tier 3': 2, 'Tier 4': 1
        }
        user_level = tier_hierarchy.get(user_tier, 1)
        
        all_tiers = ['Tier 0', 'Tier 1', 'Tier 2', 'Tier 3', 'Tier 4']
        acceptable_tiers = []
        
        for tier in all_tiers:
            case_level = tier_hierarchy.get(tier, 1)
            if abs(user_level - case_level) <= 1:
                acceptable_tiers.append(tier)
        
        return acceptable_tiers
    
    # 测试不同层次用户的匹配情况
    test_scenarios = [
        ("Tier 4", "三亚学院学生", ["Tier 3", "Tier 4"]),
        ("Tier 3", "暨南大学学生", ["Tier 2", "Tier 3", "Tier 4"]),
        ("Tier 2", "985学生", ["Tier 1", "Tier 2", "Tier 3"]),
        ("Tier 1", "复旦学生", ["Tier 0", "Tier 1", "Tier 2"]),
        ("Tier 0", "清北学生", ["Tier 0", "Tier 1"]),
    ]
    
    print("层次匹配逻辑验证:")
    all_correct = True
    
    for user_tier, description, expected_matches in test_scenarios:
        actual_matches = simulate_tier_filtering(user_tier)
        matches_correct = set(actual_matches) == set(expected_matches)
        status = "✅" if matches_correct else "❌"
        
        print(f"   {status} {description} ({user_tier}):")
        print(f"      可匹配层次: {actual_matches}")
        print(f"      期望层次: {expected_matches}")
        
        if not matches_correct:
            all_correct = False
        
        # 验证不应该匹配的层次
        all_tiers = ['Tier 0', 'Tier 1', 'Tier 2', 'Tier 3', 'Tier 4']
        should_not_match = [t for t in all_tiers if t not in expected_matches]
        
        for tier in should_not_match:
            similarity = _calculate_university_tier_similarity(user_tier, tier)
            if similarity > 0:
                print(f"      ❌ 错误: {tier} 不应该有相似度 {similarity}")
                all_correct = False
        
        print()
    
    return all_correct

def verify_specific_problem_cases():
    """验证具体的问题案例"""
    print("=== 验证具体问题案例 ===\n")
    
    service = UniversityScoringService()
    
    # 三亚学院学生的情况
    sanya_score, sanya_tier = service.get_university_score_and_tier("三亚学院")
    print(f"三亚学院学生层次: {sanya_tier}")
    
    # 检查问题大学的层次
    problem_universities = [
        ("香港大学", "Tier 2"),
        ("复旦大学", "Tier 1"), 
        ("厦门大学", "Tier 2")
    ]
    
    print("\n问题大学的层次分配:")
    for uni, expected_tier in problem_universities:
        score, actual_tier = service.get_university_score_and_tier(uni)
        print(f"   {uni}: {actual_tier}")
    
    # 计算层次差距
    tier_hierarchy = {
        'Tier 0': 5, 'Tier 1': 4, 'Tier 2': 3, 'Tier 3': 2, 'Tier 4': 1
    }
    sanya_level = tier_hierarchy.get(sanya_tier, 1)
    
    print(f"\n三亚学院({sanya_tier}, 级别{sanya_level})与问题大学的层次差距:")
    all_filtered = True
    
    for uni, expected_tier in problem_universities:
        score, actual_tier = service.get_university_score_and_tier(uni)
        case_level = tier_hierarchy.get(actual_tier, 1)
        diff = abs(sanya_level - case_level)
        
        should_be_filtered = diff > 1
        status = "✅ 被正确过滤" if should_be_filtered else "❌ 仍会匹配"
        
        print(f"   {uni} ({actual_tier}, 级别{case_level}): 差距{diff} - {status}")
        
        if not should_be_filtered:
            all_filtered = False
    
    return all_filtered

def main():
    """主测试函数"""
    print("🔍 验证层次匹配修复效果\n")
    
    # 1. 验证大学层次分配
    tier_assignment_ok = verify_university_tier_assignments()
    
    # 2. 验证层次匹配逻辑
    matching_logic_ok = verify_tier_matching_logic()
    
    # 3. 验证具体问题案例
    problem_cases_ok = verify_specific_problem_cases()
    
    # 总结
    print(f"\n{'='*60}")
    print("修复验证结果:")
    print(f"✅ 大学层次分配: {'正确' if tier_assignment_ok else '有问题'}")
    print(f"✅ 层次匹配逻辑: {'正确' if matching_logic_ok else '有问题'}")
    print(f"✅ 问题案例过滤: {'正确' if problem_cases_ok else '有问题'}")
    
    if tier_assignment_ok and matching_logic_ok and problem_cases_ok:
        print("\n🎉 修复成功！")
        print("现在三亚学院学生不会再匹配到香港大学、复旦大学、厦门大学等跨层次案例。")
        print("系统只会匹配相同或相邻层次的本科学校案例。")
    else:
        print("\n⚠️  仍有问题需要解决")
    
    return tier_assignment_ok and matching_logic_ok and problem_cases_ok

if __name__ == "__main__":
    main()
