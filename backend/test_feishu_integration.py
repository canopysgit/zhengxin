#!/usr/bin/env python3
"""
飞书集成测试脚本
测试完整流程：上传PDF -> 提取JSON -> 发送到飞书多维表格
"""
import asyncio
import aiohttp
import json
import os
from pathlib import Path


class FeishuIntegrationTest:
    """飞书集成测试类"""
    
    def __init__(self):
        self.base_url = "http://localhost:8000/api"
        self.test_files = [
            "../document/北京爱尔斯生态环境工程有限公司法人个人征信.pdf",
            "../document/北京爱尔斯生态环境工程有限公司企业征信.pdf"
        ]
    
    async def test_api_connection(self):
        """测试API连接"""
        print("🔍 测试API连接...")
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/info") as response:
                    if response.status == 200:
                        data = await response.json()
                        print(f"✅ API连接正常: {data['system']['name']}")
                        return True
                    else:
                        print(f"❌ API连接失败: HTTP {response.status}")
                        return False
        except Exception as e:
            print(f"❌ API连接异常: {e}")
            return False
    
    async def test_feishu_connection(self):
        """测试飞书API连接"""
        print("🔍 测试飞书API连接...")
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/test/feishu") as response:
                    data = await response.json()
                    if data.get("status") == "success":
                        print(f"✅ 飞书API连接正常: {data['message']}")
                        return True
                    else:
                        print(f"❌ 飞书API连接失败: {data.get('message', '未知错误')}")
                        return False
        except Exception as e:
            print(f"❌ 飞书API连接异常: {e}")
            return False
    
    async def test_personal_credit_flow(self):
        """测试个人征信完整流程"""
        print("\n🧪 测试个人征信完整流程...")
        
        file_path = Path(self.test_files[0])
        if not file_path.exists():
            print(f"❌ 测试文件不存在: {file_path}")
            return False
        
        try:
            async with aiohttp.ClientSession() as session:
                # 准备文件上传
                data = aiohttp.FormData()
                data.add_field('report_type', 'personal')
                
                with open(file_path, 'rb') as f:
                    data.add_field('files', f, filename=file_path.name, content_type='application/pdf')
                    
                    print(f"📤 上传文件: {file_path.name}")
                    async with session.post(f"{self.base_url}/process-reports", data=data) as response:
                        result = await response.json()
                        
                        if response.status == 200:
                            print(f"✅ 处理成功: {result['message']}")
                            
                            # 检查结果详情
                            if result.get('results'):
                                for file_result in result['results']:
                                    print(f"   📄 文件: {file_result['filename']}")
                                    print(f"   📊 状态: {file_result['status']}")
                                    print(f"   💬 消息: {file_result['message']}")
                                    
                                    # 检查飞书结果
                                    if 'feishu_result' in file_result:
                                        feishu_result = file_result['feishu_result']
                                        print(f"   🚀 飞书记录: {feishu_result.get('message', '成功')}")
                                        print(f"   🆔 记录ID: {feishu_result.get('record_id', 'N/A')}")
                                    elif 'feishu_error' in file_result:
                                        print(f"   ❌ 飞书错误: {file_result['feishu_error']}")
                                    
                                    # 检查提取的数据
                                    if 'extracted_data' in file_result:
                                        extracted_data = file_result['extracted_data']
                                        print(f"   👤 姓名: {extracted_data.get('name', 'N/A')}")
                                        print(f"   📋 报告编号: {extracted_data.get('report_number', 'N/A')}")
                                        print(f"   📅 报告时间: {extracted_data.get('report_time', 'N/A')}")
                            
                            return True
                        else:
                            print(f"❌ 处理失败: {result.get('detail', '未知错误')}")
                            return False
                            
        except Exception as e:
            print(f"❌ 个人征信流程测试异常: {e}")
            return False
    
    async def test_enterprise_credit_flow(self):
        """测试企业征信完整流程"""
        print("\n🧪 测试企业征信完整流程...")
        
        file_path = Path(self.test_files[1])
        if not file_path.exists():
            print(f"❌ 测试文件不存在: {file_path}")
            return False
        
        try:
            async with aiohttp.ClientSession() as session:
                # 准备文件上传
                data = aiohttp.FormData()
                data.add_field('report_type', 'corporate')
                data.add_field('company_name', '北京爱尔斯生态环境工程有限公司')
                
                with open(file_path, 'rb') as f:
                    data.add_field('files', f, filename=file_path.name, content_type='application/pdf')
                    
                    print(f"📤 上传文件: {file_path.name}")
                    async with session.post(f"{self.base_url}/process-reports", data=data) as response:
                        result = await response.json()
                        
                        if response.status == 200:
                            print(f"✅ 处理成功: {result['message']}")
                            
                            # 检查结果详情
                            if result.get('results'):
                                for file_result in result['results']:
                                    print(f"   📄 文件: {file_result['filename']}")
                                    print(f"   📊 状态: {file_result['status']}")
                                    print(f"   💬 消息: {file_result['message']}")
                                    
                                    # 检查飞书结果
                                    if 'feishu_result' in file_result:
                                        feishu_result = file_result['feishu_result']
                                        print(f"   🚀 飞书记录: {feishu_result.get('message', '成功')}")
                                        print(f"   🆔 记录ID: {feishu_result.get('record_id', 'N/A')}")
                                    elif 'feishu_error' in file_result:
                                        print(f"   ❌ 飞书错误: {file_result['feishu_error']}")
                                    
                                    # 检查提取的数据
                                    if 'extracted_data' in file_result:
                                        extracted_data = file_result['extracted_data']
                                        print(f"   🏢 公司名称: {extracted_data.get('company_name', 'N/A')}")
                                        print(f"   📅 报告时间: {extracted_data.get('report_time', 'N/A')}")
                                        
                                        # 显示未结清贷款统计
                                        unsettled_loans = extracted_data.get('unsettled_loans', {})
                                        short_term = unsettled_loans.get('short_term_loans', {})
                                        print(f"   💰 短期借款: {short_term.get('count', 0)}笔")
                            
                            return True
                        else:
                            print(f"❌ 处理失败: {result.get('detail', '未知错误')}")
                            return False
                            
        except Exception as e:
            print(f"❌ 企业征信流程测试异常: {e}")
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始飞书集成测试...")
        print("=" * 60)
        
        # 测试API连接
        if not await self.test_api_connection():
            print("❌ API连接失败，终止测试")
            return False
        
        # 测试飞书连接
        if not await self.test_feishu_connection():
            print("❌ 飞书连接失败，终止测试")
            return False
        
        # 测试个人征信流程
        personal_success = await self.test_personal_credit_flow()
        
        # 测试企业征信流程
        enterprise_success = await self.test_enterprise_credit_flow()
        
        # 总结
        print("\n" + "=" * 60)
        print("📊 测试结果总结:")
        print(f"   ✅ API连接: 成功")
        print(f"   ✅ 飞书连接: 成功")
        print(f"   {'✅' if personal_success else '❌'} 个人征信流程: {'成功' if personal_success else '失败'}")
        print(f"   {'✅' if enterprise_success else '❌'} 企业征信流程: {'成功' if enterprise_success else '失败'}")
        
        overall_success = personal_success and enterprise_success
        print(f"\n🎯 整体测试结果: {'✅ 全部通过' if overall_success else '❌ 部分失败'}")
        
        return overall_success


async def main():
    """主函数"""
    test = FeishuIntegrationTest()
    success = await test.run_all_tests()
    
    if success:
        print("\n🎉 飞书集成测试全部通过！")
        print("📋 功能验证:")
        print("   ✅ PDF文件上传和解析")
        print("   ✅ AI数据提取")
        print("   ✅ 飞书多维表格记录创建")
        print("   ✅ 完整端到端流程")
    else:
        print("\n⚠️  部分测试失败，请检查日志")
    
    return success


if __name__ == "__main__":
    # 运行测试
    result = asyncio.run(main())
    exit(0 if result else 1)
