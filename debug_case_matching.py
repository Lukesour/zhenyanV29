#!/usr/bin/env python3
"""
调试案例匹配问题：检查为什么三亚学院仍然匹配到跨层次的案例
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.similarity_matcher import SimilarityMatcher
from services.university_scoring_service import UniversityScoringService
from models.schemas import UserBackground

def debug_case_data_source():
    """调试案例数据源"""
    print("=== 调试案例数据源 ===\n")
    
    try:
        # 初始化服务
        matcher = SimilarityMatcher()
        university_service = UniversityScoringService()
        
        print("1. 检查数据加载...")
        matcher._load_cases()
        
        if matcher.cases_df is None or matcher.cases_df.empty:
            print("❌ 没有加载到案例数据")
            return
        
        print(f"✅ 成功加载 {len(matcher.cases_df)} 个案例")
        
        print("\n2. 检查案例数据结构...")
        print("数据列:", list(matcher.cases_df.columns))
        
        print("\n3. 检查本科学校层次分配...")
        # 统计各层次的案例数量
        tier_counts = matcher.cases_df['undergraduate_university_tier'].value_counts()
        print("各层次案例数量:")
        for tier, count in tier_counts.items():
            print(f"   {tier}: {count} 个案例")
        
        print("\n4. 检查具体案例的层次分配...")
        # 检查一些具体学校的层次分配
        test_universities = ["三亚学院", "香港大学", "复旦大学", "厦门大学", "暨南大学"]
        
        for uni in test_universities:
            # 检查在案例数据中的分配
            cases_with_uni = matcher.cases_df[matcher.cases_df['undergraduate_university'] == uni]
            if not cases_with_uni.empty:
                assigned_tier = cases_with_uni.iloc[0]['undergraduate_university_tier']
                print(f"   {uni}: {assigned_tier} (在案例数据中)")
            
            # 检查服务的分配
            try:
                score, tier = university_service.get_university_score_and_tier(uni)
                print(f"   {uni}: {tier} (服务分配) - 分数: {score}")
            except Exception as e:
                print(f"   {uni}: 获取失败 - {e}")
        
        print("\n5. 模拟三亚学院学生的匹配...")
        test_user = UserBackground(
            undergraduate_university="三亚学院",
            undergraduate_major="经济学",
            gpa=61.0,
            gpa_scale="100",
            graduation_year=2024,
            target_countries=["美国"],
            target_degree_type="硕士"
        )
        
        # 获取用户层次
        user_tier = matcher._get_user_university_tier(test_user.undergraduate_university)
        print(f"用户学校层次: {test_user.undergraduate_university} -> {user_tier}")
        
        # 检查预筛选逻辑
        tier_hierarchy = {
            'Tier 0': 5, 'Tier 1': 4, 'Tier 2': 3, 'Tier 3': 2, 'Tier 4': 1
        }
        user_level = tier_hierarchy.get(user_tier, 1)
        
        def is_tier_acceptable(case_tier):
            case_level = tier_hierarchy.get(case_tier, 1)
            return abs(user_level - case_level) <= 1
        
        print(f"用户层次级别: {user_level}")
        
        # 检查案例数据中各层次是否会被过滤
        print("\n6. 检查预筛选结果...")
        for tier in ['Tier 0', 'Tier 1', 'Tier 2', 'Tier 3', 'Tier 4', '未知']:
            cases_count = len(matcher.cases_df[matcher.cases_df['undergraduate_university_tier'] == tier])
            acceptable = is_tier_acceptable(tier)
            status = "✅ 通过" if acceptable else "❌ 过滤"
            print(f"   {tier}: {cases_count} 个案例 - {status}")
        
        # 应用预筛选
        filtered_df = matcher.cases_df[
            matcher.cases_df['undergraduate_university_tier'].apply(is_tier_acceptable)
        ]
        
        print(f"\n7. 预筛选后剩余案例: {len(filtered_df)} 个")
        
        if len(filtered_df) > 0:
            print("\n预筛选后的案例本科学校示例:")
            sample_universities = filtered_df['undergraduate_university'].unique()[:10]
            for uni in sample_universities:
                tier = filtered_df[filtered_df['undergraduate_university'] == uni].iloc[0]['undergraduate_university_tier']
                print(f"   {uni} ({tier})")
        
        # 检查是否有问题案例
        print("\n8. 检查可能的问题案例...")
        problem_universities = ["香港大学", "复旦大学", "厦门大学"]
        for uni in problem_universities:
            cases_with_uni = filtered_df[filtered_df['undergraduate_university'] == uni]
            if not cases_with_uni.empty:
                tier = cases_with_uni.iloc[0]['undergraduate_university_tier']
                print(f"⚠️  发现问题: {uni} ({tier}) 仍在筛选后的案例中!")
            else:
                print(f"✅ 正常: {uni} 已被正确过滤")
        
    except Exception as e:
        print(f"❌ 调试过程中出错: {e}")
        import traceback
        traceback.print_exc()

def debug_university_tier_assignment():
    """调试大学层次分配问题"""
    print("\n=== 调试大学层次分配问题 ===\n")
    
    try:
        university_service = UniversityScoringService()
        
        # 测试一些关键大学的层次分配
        test_cases = [
            ("三亚学院", "Tier 4"),
            ("香港大学", "Tier 2"),
            ("复旦大学", "Tier 1"),
            ("厦门大学", "Tier 2"),
            ("暨南大学", "Tier 3"),
            ("清华大学", "Tier 0"),
            ("北京大学", "Tier 0"),
        ]
        
        print("检查大学层次分配:")
        for uni, expected_tier in test_cases:
            try:
                score, actual_tier = university_service.get_university_score_and_tier(uni)
                status = "✅" if actual_tier == expected_tier else "❌"
                print(f"   {status} {uni}: {actual_tier} (期望: {expected_tier}) - 分数: {score}")
                
                if actual_tier != expected_tier:
                    print(f"      ⚠️  层次分配不符合预期!")
                    
            except Exception as e:
                print(f"   ❌ {uni}: 获取失败 - {e}")
        
    except Exception as e:
        print(f"❌ 调试大学层次分配时出错: {e}")

if __name__ == "__main__":
    debug_case_data_source()
    debug_university_tier_assignment()
