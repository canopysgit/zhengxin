"""
征信报告处理工具 - 完整流程测试脚本
测试从PDF上传到JSON生成的完整过程
"""
import asyncio
import sys
import os
import json
import tempfile
from pathlib import Path
from io import BytesIO

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from app.services.pdf_service import pdf_processor
from app.services.ai_service import ai_service
from app.models.schemas import ReportType
from app.config.settings import get_settings

# 配置日志
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_sample_pdf_content():
    """创建示例PDF内容（模拟征信报告文本）"""
    personal_content = """
个人信用报告

基本信息：
姓名：张三
身份证号：110101199001011234
报告日期：2024-08-25
报告编号：CR202408250001
查询原因：本人查询

信用摘要：
信用评分：750分
信用等级：优秀
账户总数：5个
正常账户：4个
逾期账户：1个
已结清账户：0个

账户信息：
1. 招商银行信用卡
   账户状态：正常
   开户日期：2020-01-15
   信用额度：50,000元
   已用额度：15,000元
   当前余额：15,000元
   最近还款：2024-08-20

2. 工商银行个人贷款
   账户状态：逾期
   开户日期：2023-06-01
   贷款金额：200,000元
   剩余本金：180,000元
   逾期金额：5,000元
   逾期天数：30天
   最近还款：2024-07-25

3. 建设银行信用卡
   账户状态：正常
   开户日期：2021-03-10
   信用额度：30,000元
   已用额度：8,000元
   当前余额：8,000元

查询记录：
2024-08-20 招商银行 信用卡申请 机构查询
2024-07-15 工商银行 贷款审批 机构查询
2024-06-01 建设银行 信用卡申请 机构查询
2024-05-10 本人查询 个人查询 本人查询

公共记录：
无不良记录

风险分析：
整体风险等级：中等风险
主要风险因素：
- 存在逾期记录（工商银行个人贷款逾期30天）
- 信用卡使用率较高（招商银行50%，建设银行27%）

改善建议：
- 及时还清逾期款项
- 降低信用卡使用率至30%以下
- 保持良好的还款记录
"""

    corporate_content = """
企业信用报告

企业基本信息：
企业名称：北京科技有限公司
统一社会信用代码：91110000123456789X
工商注册号：110000123456789
组织机构代码：12345678-9
法定代表人：李四
注册资本：1,000万元
实缴资本：1,000万元
成立日期：2020-01-15
营业期限：2020-01-15至2050-01-14
登记机关：北京市工商行政管理局
经营范围：技术开发、技术服务、技术咨询、技术转让
公司类型：有限责任公司
行业分类：软件和信息技术服务业

信用摘要：
信用等级：AA
风险等级：低风险
信用评分：85分
授信总额：5,000万元
已用授信额度：2,000万元
可用授信额度：3,000万元
逾期金额：0元
对外担保金额：0元
最后更新日期：2024-08-25

经营信息：
经营状态：正常
所属行业：软件和信息技术服务业
主营业务：软件开发和技术服务
年营业收入：8,000万元
员工人数：150人
经营地址：北京市海淀区中关村大街1号
联系电话：010-12345678
电子邮箱：contact@company.com
公司网站：www.company.com

财务信息：
2023年度：
营业收入：8,000万元
净利润：800万元
总资产：5,000万元
总负债：2,000万元
所有者权益：3,000万元
流动比率：2.5
资产负债率：40%
净资产收益率：27%

2022年度：
营业收入：6,500万元
净利润：650万元
总资产：4,200万元
总负债：1,800万元
所有者权益：2,400万元

授信记录：
1. 中国银行
   授信类型：流动资金贷款
   授信金额：1,000万元
   已用金额：800万元
   状态：正常
   起始日期：2024-01-01
   到期日期：2024-12-31
   利率：4.35%
   担保方式：信用

2. 建设银行
   授信类型：银行承兑汇票
   授信金额：500万元
   已用金额：300万元
   状态：正常
   起始日期：2024-03-01
   到期日期：2025-02-28
   利率：3.85%
   担保方式：保证

股东信息：
1. 李四（自然人）
   出资金额：600万元
   出资比例：60%
   出资方式：货币

2. 王五（自然人）
   出资金额：400万元
   出资比例：40%
   出资方式：货币

管理人员：
1. 李四 - 法定代表人 - 2020-01-15任职
2. 王五 - 总经理 - 2020-01-15任职
3. 赵六 - 财务总监 - 2020-06-01任职

法律记录：
无诉讼记录
无行政处罚记录

风险分析：
整体风险等级：低风险
风险因素：无
预警信号：无
风险管控建议：
- 继续保持良好的经营状况
- 适度控制负债规模
- 加强现金流管理
"""
    
    return personal_content, corporate_content


async def test_pdf_processing():
    """测试PDF处理功能"""
    print("=" * 60)
    print("测试 1: PDF处理功能")
    print("=" * 60)
    
    try:
        # 创建示例文本内容
        personal_content, corporate_content = create_sample_pdf_content()
        
        # 测试文本提取质量评估
        personal_quality = pdf_processor._assess_extraction_quality(personal_content)
        corporate_quality = pdf_processor._assess_extraction_quality(corporate_content)
        
        print(f"个人征信文本质量评估:")
        print(f"  评分: {personal_quality['score']}")
        print(f"  等级: {personal_quality['level']}")
        print(f"  字符数: {personal_quality['metrics']['char_count']}")
        print(f"  中文比例: {personal_quality['metrics']['chinese_ratio']}")
        
        print(f"\n企业征信文本质量评估:")
        print(f"  评分: {corporate_quality['score']}")
        print(f"  等级: {corporate_quality['level']}")
        print(f"  字符数: {corporate_quality['metrics']['char_count']}")
        print(f"  中文比例: {corporate_quality['metrics']['chinese_ratio']}")
        
        print("✅ PDF处理功能测试通过")
        return personal_content, corporate_content
        
    except Exception as e:
        print(f"❌ PDF处理功能测试失败: {e}")
        return None, None


async def test_ai_extraction(pdf_text, report_type, company_name=None):
    """测试AI数据提取功能"""
    print(f"\n测试 2: AI数据提取功能 ({report_type.value})")
    print("=" * 60)
    
    try:
        # 调用AI服务提取数据
        result = await ai_service.extract_credit_data(
            pdf_text=pdf_text,
            report_type=report_type,
            company_name=company_name
        )
        
        print(f"✅ {report_type.value}征信数据提取成功")
        print(f"提取的数据字段: {list(result.keys())}")
        
        # 显示部分提取结果
        if report_type == ReportType.PERSONAL:
            basic_info = result.get('basic_info', {})
            credit_summary = result.get('credit_summary', {})
            print(f"姓名: {basic_info.get('name', 'N/A')}")
            print(f"信用评分: {credit_summary.get('credit_score', 'N/A')}")
            print(f"账户数量: {len(result.get('account_info', []))}")
        else:
            company_info = result.get('company_info', {})
            credit_summary = result.get('credit_summary', {})
            print(f"企业名称: {company_info.get('company_name', 'N/A')}")
            print(f"信用等级: {credit_summary.get('credit_rating', 'N/A')}")
            print(f"授信记录数量: {len(result.get('credit_records', []))}")
        
        return result
        
    except Exception as e:
        print(f"❌ {report_type.value}征信数据提取失败: {e}")
        return None


async def test_json_output(extracted_data, report_type):
    """测试JSON输出格式"""
    print(f"\n测试 3: JSON输出格式 ({report_type.value})")
    print("=" * 60)
    
    try:
        if not extracted_data:
            print("❌ 无提取数据，跳过JSON测试")
            return False
        
        # 转换为JSON字符串
        json_str = json.dumps(extracted_data, ensure_ascii=False, indent=2)
        
        # 验证JSON格式
        parsed_data = json.loads(json_str)
        
        print(f"✅ JSON格式验证通过")
        print(f"JSON大小: {len(json_str)} 字符")
        print(f"包含字段: {len(parsed_data)} 个")
        
        # 保存到文件
        output_file = f"test_output_{report_type.value}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(json_str)
        
        print(f"JSON已保存到: {output_file}")
        
        # 显示JSON预览（前500字符）
        print(f"\nJSON预览:")
        print(json_str[:500] + "..." if len(json_str) > 500 else json_str)
        
        return True
        
    except Exception as e:
        print(f"❌ JSON输出测试失败: {e}")
        return False


async def test_full_process():
    """测试完整流程"""
    print("🚀 开始完整流程测试")
    print("测试流程: PDF文本 → AI提取 → JSON生成")
    
    # 检查环境配置
    settings = get_settings()
    if not settings.GEMINI_API_KEY:
        print("⚠️  警告：Gemini API密钥未配置，AI提取可能失败")
    
    # 步骤1: 测试PDF处理
    personal_content, corporate_content = await test_pdf_processing()
    if not personal_content or not corporate_content:
        print("❌ PDF处理失败，终止测试")
        return
    
    # 步骤2: 测试个人征信AI提取
    personal_result = await test_ai_extraction(
        personal_content, 
        ReportType.PERSONAL
    )
    
    # 步骤3: 测试企业征信AI提取
    corporate_result = await test_ai_extraction(
        corporate_content, 
        ReportType.CORPORATE,
        "北京科技有限公司"
    )
    
    # 步骤4: 测试JSON输出
    personal_json_ok = await test_json_output(personal_result, ReportType.PERSONAL)
    corporate_json_ok = await test_json_output(corporate_result, ReportType.CORPORATE)
    
    # 测试结果汇总
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    results = [
        ("PDF处理", personal_content is not None and corporate_content is not None),
        ("个人征信AI提取", personal_result is not None),
        ("企业征信AI提取", corporate_result is not None),
        ("个人征信JSON输出", personal_json_ok),
        ("企业征信JSON输出", corporate_json_ok),
    ]
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 完整流程测试全部通过！")
        print("\n📋 测试总结:")
        print("- PDF文本处理正常")
        print("- AI数据提取功能正常")
        print("- JSON格式输出正确")
        print("- 个人和企业征信都支持")
        print("\n✅ 系统已准备就绪，可以处理真实的征信报告PDF文件！")
    else:
        print("⚠️  部分测试失败，请检查配置和实现")
        if not settings.GEMINI_API_KEY:
            print("💡 提示：请确保Gemini API密钥已正确配置")


if __name__ == "__main__":
    asyncio.run(test_full_process())
