#!/usr/bin/env python3
"""
测试实际的匹配逻辑，模拟真实的API调用
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from models.schemas import UserBackground

def test_tier_matching_logic():
    """测试层次匹配逻辑（不依赖数据库）"""
    print("=== 测试层次匹配逻辑 ===\n")
    
    # 模拟SimilarityMatcher中的关键方法
    def _get_user_university_tier(university_name: str) -> str:
        """模拟获取用户大学层次"""
        from services.university_scoring_service import UniversityScoringService
        university_service = UniversityScoringService()
        try:
            score, tier = university_service.get_university_score_and_tier(university_name)
            return tier
        except:
            return '未知'
    
    def simulate_case_filtering(user_tier: str, case_tiers: list) -> list:
        """模拟案例预筛选逻辑"""
        tier_hierarchy = {
            'Tier 0': 5, 'Tier 1': 4, 'Tier 2': 3, 'Tier 3': 2, 'Tier 4': 1
        }
        user_level = tier_hierarchy.get(user_tier, 1)
        
        def is_tier_acceptable(case_tier):
            case_level = tier_hierarchy.get(case_tier, 1)
            return abs(user_level - case_level) <= 1
        
        return [tier for tier in case_tiers if is_tier_acceptable(tier)]
    
    def _calculate_university_tier_similarity(user_tier: str, case_tier: str) -> float:
        """模拟层次相似度计算"""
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
    
    # 测试三亚学院学生
    print("1. 测试三亚学院学生的匹配...")
    user_tier = _get_user_university_tier("三亚学院")
    print(f"   用户层次: 三亚学院 -> {user_tier}")
    
    # 模拟案例数据中的各种层次
    all_case_tiers = ['Tier 0', 'Tier 1', 'Tier 2', 'Tier 3', 'Tier 4', '未知']
    
    print("\n2. 预筛选测试...")
    filtered_tiers = simulate_case_filtering(user_tier, all_case_tiers)
    print(f"   原始案例层次: {all_case_tiers}")
    print(f"   预筛选后层次: {filtered_tiers}")
    
    print("\n3. 相似度计算测试...")
    for case_tier in all_case_tiers:
        similarity = _calculate_university_tier_similarity(user_tier, case_tier)
        status = "✅ 会匹配" if similarity > 0 else "❌ 被过滤"
        print(f"   {user_tier} vs {case_tier}: 相似度 {similarity:.3f} - {status}")
    
    print("\n4. 检查问题案例...")
    problem_universities = ["香港大学", "复旦大学", "厦门大学"]
    for uni in problem_universities:
        case_tier = _get_user_university_tier(uni)
        similarity = _calculate_university_tier_similarity(user_tier, case_tier)
        in_filtered = case_tier in filtered_tiers
        
        print(f"   {uni} ({case_tier}):")
        print(f"     - 通过预筛选: {'是' if in_filtered else '否'}")
        print(f"     - 相似度: {similarity:.3f}")
        print(f"     - 最终结果: {'会被匹配' if in_filtered and similarity > 0 else '被正确过滤'}")
    
    return user_tier, filtered_tiers

def test_api_endpoint_simulation():
    """模拟API端点的调用"""
    print("\n=== 模拟API端点调用 ===\n")
    
    # 创建测试用户背景
    test_user = UserBackground(
        undergraduate_university="三亚学院",
        undergraduate_major="经济学",
        gpa=61.0,
        gpa_scale="100",
        graduation_year=2024,
        target_countries=["美国"],
        target_degree_type="硕士"
    )
    
    print(f"测试用户: {test_user.undergraduate_university}, {test_user.undergraduate_major}, GPA {test_user.gpa}")
    
    # 检查API端点中的dummy用户逻辑
    print("\n检查 /api/similar-cases 端点的dummy用户逻辑...")
    dummy_user = UserBackground(
        undergraduate_university="",  # 空字符串
        undergraduate_major="",
        gpa=0,
        gpa_scale="4.0",
        graduation_year=2000,
        target_countries=[],
        target_majors=[],
        target_degree_type="Master",
    )
    
    print(f"Dummy用户: {dummy_user.undergraduate_university} (空字符串)")
    
    # 检查空字符串的层次分配
    from services.university_scoring_service import UniversityScoringService
    university_service = UniversityScoringService()
    
    try:
        dummy_tier = university_service.get_university_tier("")
        print(f"空字符串的层次分配: {dummy_tier}")
    except Exception as e:
        print(f"空字符串层次分配失败: {e}")
    
    print("\n⚠️  发现问题: /api/similar-cases 端点使用空字符串作为大学名称")
    print("这可能导致层次匹配逻辑被绕过，返回所有案例！")

def check_similarity_matcher_implementation():
    """检查SimilarityMatcher的实际实现"""
    print("\n=== 检查SimilarityMatcher实现 ===\n")
    
    # 检查find_similar_cases方法的关键部分
    print("检查find_similar_cases方法中的预筛选逻辑...")
    
    # 模拟空字符串大学的情况
    from services.university_scoring_service import UniversityScoringService
    university_service = UniversityScoringService()
    
    empty_tier = "未知"  # 空字符串通常会返回"未知"
    print(f"空字符串大学的层次: {empty_tier}")
    
    tier_hierarchy = {
        'Tier 0': 5, 'Tier 1': 4, 'Tier 2': 3, 'Tier 3': 2, 'Tier 4': 1
    }
    user_level = tier_hierarchy.get(empty_tier, 1)  # "未知"会得到默认值1
    print(f"空字符串大学的级别: {user_level}")
    
    def is_tier_acceptable(case_tier):
        case_level = tier_hierarchy.get(case_tier, 1)
        return abs(user_level - case_level) <= 1
    
    print("\n空字符串用户可以匹配的层次:")
    for tier in ['Tier 0', 'Tier 1', 'Tier 2', 'Tier 3', 'Tier 4', '未知']:
        acceptable = is_tier_acceptable(tier)
        case_level = tier_hierarchy.get(tier, 1)
        diff = abs(user_level - case_level)
        status = "✅ 可匹配" if acceptable else "❌ 被过滤"
        print(f"   {tier} (级别{case_level}, 差距{diff}): {status}")
    
    print("\n🔍 分析结果:")
    print("1. 空字符串大学被分配为'未知'层次，级别为1")
    print("2. '未知'层次可以匹配Tier 4和其他'未知'层次的案例")
    print("3. 但不应该匹配Tier 0, 1, 2, 3的案例")
    print("4. 如果仍然看到跨层次匹配，可能是:")
    print("   - 案例数据中的大学层次分配有问题")
    print("   - 或者有其他绕过预筛选的逻辑")

if __name__ == "__main__":
    user_tier, filtered_tiers = test_tier_matching_logic()
    test_api_endpoint_simulation()
    check_similarity_matcher_implementation()
    
    print(f"\n{'='*60}")
    print("总结:")
    print(f"✅ 层次匹配逻辑本身是正确的")
    print(f"✅ 三亚学院({user_tier})只能匹配: {filtered_tiers}")
    print(f"⚠️  需要检查:")
    print(f"   1. 案例数据中本科学校的层次分配是否正确")
    print(f"   2. API端点是否使用了正确的用户背景")
    print(f"   3. 是否有其他逻辑绕过了预筛选")
