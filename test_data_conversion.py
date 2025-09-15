#!/usr/bin/env python3
"""
测试数据转换脚本
"""

import json
import sys
import os

# 添加backend目录到Python路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.append(backend_path)

# 确保加载正确的环境变量
from dotenv import load_dotenv
load_dotenv(os.path.join(backend_path, "config.env"))

from supabase import create_client, Client
from config.settings import settings

def test_data_conversion():
    """测试数据转换"""
    print("Loading test data...")
    
    # 加载前10条记录进行测试
    with open('data/structured_student_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    test_data = data[:10]
    print(f"Loaded {len(test_data)} test records")
    
    # 转换数据
    converted_data = []
    for record in test_data:
        converted_record = {}
        
        # 提取所需字段
        required_fields = [
            'case_id', 'student_name', 'admitted_school', 'admitted_major',
            'graduation_school', 'undergraduate_major', 'city', 'experience_list',
            'is_recent_graduate', 'work_experience_years', 'gpa_4_scale',
            'ielts', 'toefl', 'cet6'
        ]
        
        for field in required_fields:
            value = record.get(field)
            
            if field == 'case_id':
                converted_record[field] = str(value) if value is not None else None
            elif field == 'experience_list':
                converted_record[field] = value if isinstance(value, list) else []
            elif field in ['gpa_4_scale', 'ielts']:
                if value is not None:
                    try:
                        converted_record[field] = float(value)
                    except (ValueError, TypeError):
                        converted_record[field] = None
                else:
                    converted_record[field] = None
            elif field in ['toefl', 'cet6', 'work_experience_years']:
                if value is not None:
                    try:
                        converted_record[field] = int(float(value))
                    except (ValueError, TypeError):
                        converted_record[field] = None
                else:
                    converted_record[field] = None
            else:
                converted_record[field] = value
        
        converted_data.append(converted_record)
    
    # 显示转换结果
    print("\nConverted data sample:")
    for i, record in enumerate(converted_data[:3]):
        print(f"\nRecord {i+1}:")
        for key, value in record.items():
            print(f"  {key}: {value} ({type(value).__name__})")
    
    # 测试上传到Supabase
    print("\nTesting Supabase upload...")
    try:
        client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        
        # 只上传第一条记录进行测试
        test_record = converted_data[0]
        print(f"Uploading test record: {test_record['case_id']}")
        
        result = client.table('cases').upsert([test_record], on_conflict='case_id').execute()
        
        if hasattr(result, 'data') and result.data:
            print("✅ Test upload successful!")
            print(f"Uploaded record ID: {result.data[0].get('id')}")
        else:
            print("❌ Test upload failed - no data returned")
            
    except Exception as e:
        print(f"❌ Test upload failed: {str(e)}")
    
    return converted_data

if __name__ == "__main__":
    test_data_conversion()
