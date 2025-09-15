#!/usr/bin/env python3
"""
测试修改后的相似案例匹配功能
"""

import sys
import os
import asyncio

# 添加backend目录到Python路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.append(backend_path)

# 确保加载正确的环境变量
from dotenv import load_dotenv
load_dotenv(os.path.join(backend_path, "config.env"))

from services.similarity_matcher import SimilarityMatcher
from models.schemas import UserBackground

def test_similarity_matcher():
    """测试相似案例匹配功能"""
    print("Testing similarity matcher with new cases table...")
    
    try:
        # 创建相似度匹配器
        matcher = SimilarityMatcher()
        
        # 创建测试用户背景
        test_user = UserBackground(
            undergraduate_university="北京大学",
            undergraduate_major="计算机科学与技术",
            gpa=3.8,
            gpa_scale="4.0",
            graduation_year=2023,
            target_countries=["中国香港"],
            target_majors=["计算机科学"],
            target_degree_type="Master",
            language_test_type="IELTS",
            language_total_score=7.0,
            research_experiences=[
                {"name": "机器学习项目", "description": "深度学习研究"}
            ],
            internship_experiences=[
                {"company": "腾讯", "position": "软件工程师实习生", "description": "后端开发"}
            ],
            other_experiences=[]
        )
        
        print(f"测试用户背景:")
        print(f"  学校: {test_user.undergraduate_university}")
        print(f"  专业: {test_user.undergraduate_major}")
        print(f"  GPA: {test_user.gpa}")
        print(f"  目标国家: {test_user.target_countries}")
        print(f"  语言成绩: {test_user.language_test_type} {test_user.language_total_score}")
        
        # 查找相似案例
        print("\n正在查找相似案例...")
        similar_cases = matcher.find_similar_cases(test_user, top_n=10)
        
        print(f"\n找到 {len(similar_cases)} 个相似案例:")
        
        for i, case in enumerate(similar_cases[:5]):
            case_data = case['case_data']
            scores = case['component_scores']
            print(f"\n案例 {i+1}:")
            print(f"  案例ID: {case_data.get('original_id', 'N/A')}")
            print(f"  录取学校: {case_data.get('admitted_university', 'N/A')}")
            print(f"  录取专业: {case_data.get('admitted_program', 'N/A')}")
            print(f"  本科学校: {case_data.get('undergraduate_university', 'N/A')}")
            print(f"  本科专业: {case_data.get('undergraduate_major', 'N/A')}")
            print(f"  GPA: {case_data.get('gpa_4_scale', 'N/A')}")
            print(f"  总相似度: {case['similarity_score']:.3f}")
            print(f"  分项得分:")
            print(f"    专业: {scores['major']:.3f}")
            print(f"    GPA: {scores['gpa']:.3f}")
            print(f"    院校层级: {scores['tier']:.3f}")
            print(f"    语言: {scores['language']:.3f}")
            print(f"    经历: {scores['experience']:.3f}")
        
        print("\n✅ 相似案例匹配测试成功!")
        return True
        
    except Exception as e:
        print(f"❌ 相似案例匹配测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_data_loading():
    """测试数据加载"""
    print("Testing data loading from cases table...")
    
    try:
        matcher = SimilarityMatcher()
        matcher._load_cases()
        
        if matcher.cases_df is not None and not matcher.cases_df.empty:
            print(f"✅ 成功加载 {len(matcher.cases_df)} 条案例数据")
            
            # 显示数据样本
            print("\n数据样本:")
            sample = matcher.cases_df.head(3)
            for idx, row in sample.iterrows():
                print(f"  案例 {idx+1}:")
                print(f"    ID: {row['id']}")
                print(f"    原始ID: {row['original_id']}")
                print(f"    录取学校: {row['admitted_university']}")
                print(f"    本科学校: {row['undergraduate_university']}")
                print(f"    GPA: {row['gpa_4_scale']}")
                print(f"    院校层级: {row['undergraduate_university_tier']}")
                print(f"    专业类别: {row['undergraduate_major_category']}")
            
            return True
        else:
            print("❌ 数据加载失败 - 没有数据")
            return False
            
    except Exception as e:
        print(f"❌ 数据加载测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("测试修改后的相似案例匹配功能")
    print("=" * 50)
    
    # 测试数据加载
    data_test_passed = test_data_loading()
    
    print("\n" + "=" * 50)
    
    # 如果数据加载成功，测试相似案例匹配
    if data_test_passed:
        similarity_test_passed = test_similarity_matcher()
    else:
        similarity_test_passed = False
    
    print("\n" + "=" * 50)
    print("测试结果:")
    print(f"  数据加载: {'✅ 通过' if data_test_passed else '❌ 失败'}")
    print(f"  相似案例匹配: {'✅ 通过' if similarity_test_passed else '❌ 失败'}")
    
    if data_test_passed and similarity_test_passed:
        print("\n🎉 所有测试通过！相似案例功能已成功切换到cases表")
    else:
        print("\n⚠️  部分测试失败，需要进一步调试")
