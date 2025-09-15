#!/usr/bin/env python3
"""
数据提取脚本：从structured_student_data.json提取指定字段并上传到Supabase cases表
"""

import json
import logging
import sys
import os
from typing import List, Dict, Any, Optional
from supabase import create_client, Client

# 添加backend目录到Python路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.append(backend_path)

# 确保加载正确的环境变量
from dotenv import load_dotenv
load_dotenv(os.path.join(backend_path, "config.env"))

from config.settings import settings

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CasesDataExtractor:
    """案例数据提取器"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self._initialize_client()
    
    def _initialize_client(self):
        """初始化Supabase客户端"""
        try:
            if not settings.use_supabase:
                raise Exception("Supabase not configured")
            
            self.client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
            logger.info("Supabase client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {str(e)}")
            raise Exception(f"Supabase连接失败: {str(e)}")
    
    def load_source_data(self, file_path: str) -> List[Dict[str, Any]]:
        """加载源数据文件"""
        try:
            logger.info(f"Loading data from {file_path}...")
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Loaded {len(data)} records from source file")
            return data
        except Exception as e:
            logger.error(f"Failed to load source data: {str(e)}")
            raise Exception(f"加载源数据失败: {str(e)}")
    
    def extract_required_fields(self, source_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """提取所需字段并去重"""
        required_fields = [
            'case_id',
            'student_name',
            'admitted_school',
            'admitted_major',
            'graduation_school',
            'undergraduate_major',
            'city',
            'experience_list',
            'is_recent_graduate',
            'work_experience_years',
            'gpa_4_scale',
            'ielts',
            'toefl',
            'cet6'
        ]

        extracted_data = []
        seen_case_ids = set()

        for record in source_data:
            case_id = str(record.get('case_id')) if record.get('case_id') is not None else None

            # 跳过重复的case_id
            if case_id in seen_case_ids:
                continue

            if case_id is not None:
                seen_case_ids.add(case_id)

            extracted_record = {}

            for field in required_fields:
                value = record.get(field)

                # 处理特殊字段
                if field == 'case_id':
                    # 确保case_id是字符串
                    extracted_record[field] = case_id
                elif field == 'experience_list':
                    # 确保experience_list是列表，如果为空则设为空列表
                    extracted_record[field] = value if isinstance(value, list) else []
                elif field in ['gpa_4_scale', 'ielts']:
                    # 浮点数字段，确保是数字或None
                    if value is not None:
                        try:
                            extracted_record[field] = float(value)
                        except (ValueError, TypeError):
                            extracted_record[field] = None
                    else:
                        extracted_record[field] = None
                elif field in ['toefl', 'cet6', 'work_experience_years']:
                    # 整数字段，确保是整数或None
                    if value is not None:
                        try:
                            # 先转换为浮点数，再转换为整数（处理"548.0"这种情况）
                            extracted_record[field] = int(float(value))
                        except (ValueError, TypeError):
                            extracted_record[field] = None
                    else:
                        extracted_record[field] = None
                else:
                    # 其他字段直接复制
                    extracted_record[field] = value

            extracted_data.append(extracted_record)

        logger.info(f"Extracted {len(extracted_data)} unique records with required fields (removed {len(source_data) - len(extracted_data)} duplicates)")
        return extracted_data
    
    def create_cases_table(self):
        """创建cases表（通过SQL）"""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS cases (
            id SERIAL PRIMARY KEY,
            case_id TEXT UNIQUE NOT NULL,
            student_name TEXT,
            admitted_school TEXT,
            admitted_major TEXT,
            graduation_school TEXT,
            undergraduate_major TEXT,
            city TEXT,
            experience_list JSONB DEFAULT '[]'::jsonb,
            is_recent_graduate BOOLEAN,
            work_experience_years INTEGER,
            gpa_4_scale DECIMAL(3,2),
            ielts DECIMAL(3,1),
            toefl INTEGER,
            cet6 INTEGER,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        
        -- 创建索引以提高查询性能
        CREATE INDEX IF NOT EXISTS idx_cases_case_id ON cases(case_id);
        CREATE INDEX IF NOT EXISTS idx_cases_admitted_school ON cases(admitted_school);
        CREATE INDEX IF NOT EXISTS idx_cases_graduation_school ON cases(graduation_school);
        CREATE INDEX IF NOT EXISTS idx_cases_gpa ON cases(gpa_4_scale);
        CREATE INDEX IF NOT EXISTS idx_cases_city ON cases(city);
        """
        
        logger.info("Creating cases table...")
        logger.info("请在Supabase SQL编辑器中执行以下SQL语句:")
        logger.info("=" * 50)
        logger.info(create_table_sql)
        logger.info("=" * 50)
        
        # 注意：Supabase Python客户端不支持直接执行DDL语句
        # 需要在Supabase控制台的SQL编辑器中手动执行
        
        input("请在Supabase控制台执行上述SQL后，按Enter键继续...")
    
    def upload_data_to_supabase(self, data: List[Dict[str, Any]], batch_size: int = 1000):
        """批量上传数据到Supabase"""
        if not self.client:
            raise Exception("Supabase client not initialized")
        
        total_records = len(data)
        logger.info(f"Starting upload of {total_records} records to Supabase...")
        
        # 分批上传
        for i in range(0, total_records, batch_size):
            batch = data[i:i + batch_size]
            batch_num = i // batch_size + 1
            total_batches = (total_records + batch_size - 1) // batch_size
            
            try:
                logger.info(f"Uploading batch {batch_num}/{total_batches} ({len(batch)} records)...")
                
                # 使用insert插入数据（数据已去重）
                result = self.client.table('cases').insert(batch).execute()
                
                if hasattr(result, 'data') and result.data:
                    logger.info(f"Batch {batch_num} uploaded successfully")
                else:
                    logger.warning(f"Batch {batch_num} upload returned no data")
                
            except Exception as e:
                logger.error(f"Failed to upload batch {batch_num}: {str(e)}")
                # 继续处理下一批，不中断整个过程
                continue
        
        logger.info("Data upload completed!")
    
    def run_extraction(self, source_file: str = "data/structured_student_data.json", test_mode: bool = False):
        """运行完整的数据提取流程"""
        try:
            # 1. 加载源数据
            source_data = self.load_source_data(source_file)

            # 测试模式：只处理前100条记录
            if test_mode:
                source_data = source_data[:100]
                logger.info(f"Test mode: processing only {len(source_data)} records")

            # 2. 提取所需字段
            extracted_data = self.extract_required_fields(source_data)

            # 3. 创建表（需要手动执行SQL）
            if not test_mode:
                self.create_cases_table()
            else:
                logger.info("Test mode: skipping table creation")
                input("Press Enter to continue with test upload...")

            # 4. 上传数据
            self.upload_data_to_supabase(extracted_data)

            logger.info("Data extraction and upload completed successfully!")

        except Exception as e:
            logger.error(f"Data extraction failed: {str(e)}")
            raise

def main():
    """主函数"""
    try:
        extractor = CasesDataExtractor()
        # 检查是否是测试模式
        test_mode = len(sys.argv) > 1 and sys.argv[1] == "--test"
        extractor.run_extraction(test_mode=test_mode)
    except Exception as e:
        logger.error(f"Script execution failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
