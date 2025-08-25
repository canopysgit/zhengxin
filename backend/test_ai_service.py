"""
征信报告处理工具 - AI服务测试脚本
"""
import asyncio
import sys
import os
import logging
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from app.services.ai_service import ai_service
from app.models.schemas import ReportType
from app.config.settings import get_settings

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_ai_connection():
    """测试AI服务连接"""
    print("=" * 60)
    print("测试 1: AI服务连接测试")
    print("=" * 60)
    
    try:
        result = await ai_service.test_connection()
        print(f"状态: {result['status']}")
        print(f"消息: {result['message']}")
        if result['status'] == 'success':
            print(f"模型: {result['model']}")
            print(f"响应: {result['response']}")
        print(f"时间戳: {result['timestamp']}")
        return result['status'] == 'success'
    except Exception as e:
        print(f"连接测试失败: {e}")
        return False


async def test_personal_credit_extraction():
    """测试个人征信数据提取"""
    print("\n" + "=" * 60)
    print("测试 2: 个人征信数据提取测试")
    print("=" * 60)
    
    # 模拟个人征信报告文本
    sample_text = """
    个人信用报告
    
    基本信息：
    姓名：张三
    身份证号：110101199001011234
    报告日期：2024-08-25
    报告编号：CR202408250001
    
    信用摘要：
    信用评分：750
    信用等级：优秀
    账户总数：5
    正常账户：4
    逾期账户：1
    
    账户信息：
    1. 招商银行信用卡
       账户状态：正常
       信用额度：50000元
       已用额度：15000元
       最近还款：2024-08-20
    
    2. 工商银行个人贷款
       账户状态：逾期
       贷款金额：200000元
       剩余本金：180000元
       逾期金额：5000元
       逾期天数：30天
    
    查询记录：
    2024-08-20 招商银行 信用卡申请
    2024-07-15 工商银行 贷款审批
    """
    
    try:
        result = await ai_service.extract_credit_data(
            pdf_text=sample_text,
            report_type=ReportType.PERSONAL
        )
        
        print("提取结果：")
        print(f"基本信息: {result.get('basic_info', {})}")
        print(f"信用摘要: {result.get('credit_summary', {})}")
        print(f"账户数量: {len(result.get('account_info', []))}")
        print(f"查询记录数量: {len(result.get('query_records', []))}")
        print(f"元数据: {result.get('_metadata', {})}")
        
        return True
        
    except Exception as e:
        print(f"个人征信提取测试失败: {e}")
        return False


async def test_corporate_credit_extraction():
    """测试企业征信数据提取"""
    print("\n" + "=" * 60)
    print("测试 3: 企业征信数据提取测试")
    print("=" * 60)
    
    # 模拟企业征信报告文本
    sample_text = """
    企业信用报告
    
    企业基本信息：
    企业名称：北京科技有限公司
    统一社会信用代码：91110000123456789X
    法定代表人：李四
    注册资本：1000万元
    成立日期：2020-01-15
    经营范围：技术开发、技术服务
    
    信用摘要：
    信用等级：AA
    风险等级：低风险
    授信总额：5000万元
    已用授信：2000万元
    逾期金额：0元
    
    经营信息：
    经营状态：正常
    所属行业：软件和信息技术服务业
    年营业收入：8000万元
    员工人数：150人
    
    财务信息（2023年）：
    营业收入：8000万元
    净利润：800万元
    总资产：5000万元
    总负债：2000万元
    
    授信记录：
    中国银行 流动资金贷款 1000万元 正常
    建设银行 银行承兑汇票 500万元 正常
    """
    
    try:
        result = await ai_service.extract_credit_data(
            pdf_text=sample_text,
            report_type=ReportType.CORPORATE,
            company_name="北京科技有限公司"
        )
        
        print("提取结果：")
        print(f"企业信息: {result.get('company_info', {})}")
        print(f"信用摘要: {result.get('credit_summary', {})}")
        print(f"经营信息: {result.get('business_info', {})}")
        print(f"财务记录数量: {len(result.get('financial_info', []))}")
        print(f"授信记录数量: {len(result.get('credit_records', []))}")
        print(f"元数据: {result.get('_metadata', {})}")
        
        return True
        
    except Exception as e:
        print(f"企业征信提取测试失败: {e}")
        return False


async def test_error_handling():
    """测试错误处理"""
    print("\n" + "=" * 60)
    print("测试 4: 错误处理测试")
    print("=" * 60)
    
    try:
        # 测试空文本
        result = await ai_service.extract_credit_data(
            pdf_text="",
            report_type=ReportType.PERSONAL
        )
        print("空文本测试：应该失败但没有失败")
        return False
        
    except Exception as e:
        print(f"空文本测试：正确捕获异常 - {e}")
        
    try:
        # 测试无效文本
        result = await ai_service.extract_credit_data(
            pdf_text="这是一段无关的文本，不包含任何征信信息。",
            report_type=ReportType.PERSONAL
        )
        print("无效文本测试：可能返回空数据或异常")
        return True
        
    except Exception as e:
        print(f"无效文本测试：捕获异常 - {e}")
        return True


def check_environment():
    """检查环境配置"""
    print("=" * 60)
    print("环境配置检查")
    print("=" * 60)
    
    settings = get_settings()
    
    print(f"Gemini API Key: {'已配置' if settings.GEMINI_API_KEY else '未配置'}")
    print(f"AI请求超时: {settings.AI_REQUEST_TIMEOUT}秒")
    print(f"最大重试次数: {settings.MAX_RETRY_ATTEMPTS}")
    
    if not settings.GEMINI_API_KEY:
        print("\n⚠️  警告：Gemini API密钥未配置，测试可能失败")
        print("请在 .env 文件中配置 GEMINI_API_KEY")
        return False
    
    return True


async def main():
    """主测试函数"""
    print("🚀 开始AI服务集成测试")
    
    # 检查环境
    if not check_environment():
        print("\n❌ 环境配置检查失败，退出测试")
        return
    
    # 执行测试
    tests = [
        ("AI服务连接", test_ai_connection),
        ("个人征信提取", test_personal_credit_extraction),
        ("企业征信提取", test_corporate_credit_extraction),
        ("错误处理", test_error_handling),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ {test_name}测试异常: {e}")
            results.append((test_name, False))
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！AI服务集成成功！")
    else:
        print("⚠️  部分测试失败，请检查配置和实现")


if __name__ == "__main__":
    asyncio.run(main())
