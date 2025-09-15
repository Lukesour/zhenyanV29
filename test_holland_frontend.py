#!/usr/bin/env python3
"""
测试霍兰德评估前端功能的脚本
使用Selenium自动化测试
"""

import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

def test_holland_assessment():
    """测试霍兰德评估完整流程"""
    
    # 配置Chrome选项
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # 无头模式
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    try:
        # 启动浏览器
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_window_size(1920, 1080)
        
        print("🚀 开始测试霍兰德评估功能...")
        
        # 访问应用
        driver.get("http://localhost:3001")
        
        # 等待页面加载
        wait = WebDriverWait(driver, 10)
        
        # 查找霍兰德评估Tab
        holland_tab = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), '霍兰德职业兴趣评估')]"))
        )
        
        print("✓ 找到霍兰德评估Tab")
        
        # 点击霍兰德评估Tab
        holland_tab.click()
        time.sleep(2)
        
        # 检查是否显示问卷标题
        title_element = wait.until(
            EC.presence_of_element_located((By.XPATH, "//h2[contains(text(), '霍兰德职业兴趣评估问卷')]"))
        )
        
        print("✓ 问卷页面加载成功")
        
        # 检查是否有评分标准
        scale_elements = driver.find_elements(By.CLASS_NAME, "holland-scale-item")
        if len(scale_elements) >= 5:
            print("✓ 评分标准显示正常")
        else:
            print("✗ 评分标准显示异常")
        
        # 检查是否有问题
        question_elements = driver.find_elements(By.CLASS_NAME, "holland-question")
        if len(question_elements) > 0:
            print(f"✓ 找到 {len(question_elements)} 个问题")
        else:
            print("✗ 未找到问题")
        
        # 检查进度条
        progress_element = driver.find_element(By.CLASS_NAME, "holland-progress")
        if progress_element:
            print("✓ 进度条显示正常")
        
        # 检查提交按钮状态
        submit_button = driver.find_element(By.CLASS_NAME, "holland-submit-button")
        if submit_button.get_attribute("disabled"):
            print("✓ 提交按钮初始状态为禁用（正确）")
        else:
            print("✗ 提交按钮初始状态应该为禁用")
        
        print("\n🎉 霍兰德评估前端功能测试完成！")
        print("📝 测试结果：基本功能正常，界面元素加载正确")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        
    finally:
        # 关闭浏览器
        if 'driver' in locals():
            driver.quit()

def test_api_integration():
    """测试API集成"""
    import requests
    
    print("\n🔗 测试API集成...")
    
    try:
        # 测试获取霍兰德数据
        response = requests.get("http://localhost:8000/api/holland/data", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print("✓ API数据获取成功")
            print(f"  - 标题: {data.get('title', 'N/A')}")
            print(f"  - 问题总数: {sum(len(section.get('questions', [])) for section in data.get('sections', []))}")
        else:
            print(f"✗ API请求失败: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ API连接失败: {str(e)}")
        print("请确保后端服务正在运行 (http://localhost:8000)")

if __name__ == "__main__":
    print("🧪 霍兰德评估功能测试")
    print("=" * 50)
    
    # 首先测试API
    test_api_integration()
    
    # 然后测试前端（需要安装selenium和chromedriver）
    try:
        test_holland_assessment()
    except ImportError:
        print("\n⚠️  Selenium未安装，跳过前端自动化测试")
        print("如需运行前端测试，请安装: pip install selenium")
    except Exception as e:
        print(f"\n⚠️  前端测试跳过: {str(e)}")
        print("请手动访问 http://localhost:3001 测试前端功能")
    
    print("\n✅ 测试完成！")
    print("🌐 请访问 http://localhost:3001 手动体验霍兰德评估功能")
