#!/usr/bin/env python3
import sys
import os
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.append(backend_path)
from dotenv import load_dotenv
load_dotenv(os.path.join(backend_path, 'config.env'))
from supabase import create_client
from config.settings import settings

try:
    client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
    result = client.table('cases').select('count', count='exact').execute()
    print(f'当前cases表中的记录数: {result.count}')
except Exception as e:
    print(f'查询失败: {e}')
    # 尝试查询前几条记录
    try:
        result = client.table('cases').select('case_id').limit(5).execute()
        print(f'成功连接，前5条记录的case_id: {[r["case_id"] for r in result.data]}')
        # 手动计算总数
        all_result = client.table('cases').select('case_id').execute()
        print(f'总记录数: {len(all_result.data)}')
    except Exception as e2:
        print(f'备用查询也失败: {e2}')
