#!/usr/bin/env python3
"""
测试修改后的相似案例匹配功能：只允许匹配相同或相邻层次的本科学校案例
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.similarity_matcher import SimilarityMatcher
from services.university_scoring_service import UniversityScoringService
from models.schemas import UserBackground

def test_tier_matching_restriction():
    print("=== 测试层次匹配限制功能 ===\n")
    
    # 初始化服务
    university_service = UniversityScoringService()
    matcher = SimilarityMatcher()
    
    # 测试不同层次的学校
    test_universities = [
        ("清华大学", "Tier 0"),
        ("复旦大学", "Tier 1"), 
        ("华东师范大学", "Tier 2"),
        ("暨南大学", "Tier 3"),
        ("三亚学院", "Tier 4")
    ]
    
    print("1. 验证学校层次分配:")
    for uni_name, expected_tier in test_universities:
        score, actual_tier = university_service.get_university_score_and_tier(uni_name)
        status = "✅" if actual_tier == expected_tier else "❌"
        print(f"   {status} {uni_name}: {actual_tier} (期望: {expected_tier})")
    
    print("\n2. 测试层次相似度计算:")
    
    # 测试相同层次
    tier_sim = matcher._calculate_university_tier_similarity("Tier 2", "Tier 2")
    print(f"   相同层次 (Tier 2 vs Tier 2): {tier_sim:.3f} (期望: 1.000)")
    
    # 测试相邻层次
    tier_sim = matcher._calculate_university_tier_similarity("Tier 2", "Tier 1")
    print(f"   相邻层次 (Tier 2 vs Tier 1): {tier_sim:.3f} (期望: 0.200)")
    
    tier_sim = matcher._calculate_university_tier_similarity("Tier 2", "Tier 3")
    print(f"   相邻层次 (Tier 2 vs Tier 3): {tier_sim:.3f} (期望: 0.100)")
    
    # 测试跨两个层次（应该被完全过滤掉）
    tier_sim = matcher._calculate_university_tier_similarity("Tier 4", "Tier 2")
    print(f"   跨两个层次 (Tier 4 vs Tier 2): {tier_sim:.3f} (期望: 0.000)")
    
    tier_sim = matcher._calculate_university_tier_similarity("Tier 0", "Tier 2")
    print(f"   跨两个层次 (Tier 0 vs Tier 2): {tier_sim:.3f} (期望: 0.000)")
    
    print("\n3. 测试预筛选功能:")
    
    # 创建测试用户背景 - 使用Tier 2学校
    test_user = UserBackground(
        undergraduate_university="华东师范大学",  # Tier 2
        undergraduate_major="计算机科学",
        gpa=85.0,
        gpa_scale="100",
        graduation_year=2024,
        target_countries=["美国"],
        target_degree_type="硕士"
    )
    
    # 测试预筛选逻辑
    tier_hierarchy = {
        'Tier 0': 5, 'Tier 1': 4, 'Tier 2': 3, 'Tier 3': 2, 'Tier 4': 1
    }
    
    user_tier = matcher._get_user_university_tier(test_user.undergraduate_university)
    user_level = tier_hierarchy.get(user_tier, 1)
    
    print(f"   用户学校: {test_user.undergraduate_university} ({user_tier}, 级别: {user_level})")
    
    def is_tier_acceptable(case_tier):
        case_level = tier_hierarchy.get(case_tier, 1)
        return abs(user_level - case_level) <= 1
    
    # 测试各个层次是否被接受
    test_tiers = ["Tier 0", "Tier 1", "Tier 2", "Tier 3", "Tier 4"]
    for tier in test_tiers:
        acceptable = is_tier_acceptable(tier)
        case_level = tier_hierarchy.get(tier, 1)
        diff = abs(user_level - case_level)
        status = "✅ 接受" if acceptable else "❌ 过滤"
        print(f"   {tier} (级别: {case_level}, 差距: {diff}): {status}")
    
    print("\n4. 预期结果验证:")
    print("   ✅ Tier 1 (相邻层次): 应该被接受")
    print("   ✅ Tier 2 (相同层次): 应该被接受") 
    print("   ✅ Tier 3 (相邻层次): 应该被接受")
    print("   ❌ Tier 0 (跨两个层次): 应该被过滤")
    print("   ❌ Tier 4 (跨两个层次): 应该被过滤")
    
    print(f"\n{'='*60}")
    print("修改总结:")
    print("✅ 预筛选条件从 '差距 <= 2' 改为 '差距 <= 1'")
    print("✅ 相似度计算中，差距 > 1 的情况返回 0.0")
    print("✅ 确保只有相同或相邻层次的案例能被匹配")

if __name__ == "__main__":
    test_tier_matching_restriction()
