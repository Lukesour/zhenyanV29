#!/usr/bin/env python3
"""
测试UniversityScoringService的大学层次分配
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.university_scoring_service import UniversityScoringService

def test_university_service():
    """测试大学评分服务"""
    print("=== 测试UniversityScoringService ===\n")
    
    try:
        service = UniversityScoringService()
        
        # 测试一些关键大学
        test_universities = [
            "三亚学院",
            "香港大学", 
            "复旦大学",
            "厦门大学",
            "暨南大学",
            "清华大学",
            "北京大学",
            "华东师范大学",
            "南京信息工程大学",
            "澳门大学",
            "中央财经大学"
        ]
        
        print("测试大学层次分配:")
        for uni in test_universities:
            try:
                score, tier = service.get_university_score_and_tier(uni)
                print(f"   {uni}: {tier} (分数: {score})")
            except Exception as e:
                print(f"   {uni}: 错误 - {e}")
        
        print("\n检查配置文件中的大学列表...")
        
        # 检查三亚学院是否在配置中
        tier_4_universities = service.get_all_universities_in_tier("Tier 4")
        if "三亚学院" in tier_4_universities:
            print("✅ 三亚学院在Tier 4配置中")
        else:
            print("❌ 三亚学院不在Tier 4配置中")
            print(f"Tier 4大学列表: {tier_4_universities[:10]}...")  # 只显示前10个
        
        # 检查香港大学是否在配置中
        for tier in ["Tier 0", "Tier 1", "Tier 2", "Tier 3", "Tier 4"]:
            universities = service.get_all_universities_in_tier(tier)
            if "香港大学" in universities:
                print(f"✅ 香港大学在{tier}配置中")
                break
        else:
            print("❌ 香港大学不在任何层次配置中")
        
        # 检查复旦大学
        for tier in ["Tier 0", "Tier 1", "Tier 2", "Tier 3", "Tier 4"]:
            universities = service.get_all_universities_in_tier(tier)
            if "复旦大学" in universities:
                print(f"✅ 复旦大学在{tier}配置中")
                break
        else:
            print("❌ 复旦大学不在任何层次配置中")
        
        # 检查厦门大学
        for tier in ["Tier 0", "Tier 1", "Tier 2", "Tier 3", "Tier 4"]:
            universities = service.get_all_universities_in_tier(tier)
            if "厦门大学" in universities:
                print(f"✅ 厦门大学在{tier}配置中")
                break
        else:
            print("❌ 厦门大学不在任何层次配置中")
        
        print("\n检查默认分配逻辑...")
        default_score, default_tier = service._get_default_score_and_tier()
        print(f"默认层次: {default_tier} (分数: {default_score})")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_university_service()
