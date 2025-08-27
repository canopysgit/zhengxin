"""
征信报告处理工具 - AI提示词配置
"""
from typing import Optional


class PromptTemplates:
    """AI提示词模板类"""

    @staticmethod
    def get_personal_credit_prompt() -> str:
        """获取个人征信报告分析提示词"""
        return """
你是一个专业的个人征信报告分析专家。请仔细分析以下个人征信报告内容，并按照指定的JSON格式提取关键信息。

请提取以下信息并以JSON格式返回：

{
  "basic_info": {
    "name": "姓名",
    "id_number": "身份证号码（脱敏处理）",
    "report_date": "报告生成日期",
    "report_number": "报告编号",
    "query_reason": "查询原因"
  },
  "credit_summary": {
    "credit_score": "信用评分",
    "credit_level": "信用等级",
    "total_accounts": "账户总数",
    "normal_accounts": "正常账户数",
    "overdue_accounts": "逾期账户数",
    "closed_accounts": "已结清账户数"
  },
  "account_info": [
    {
      "account_type": "账户类型（信用卡/贷款等）",
      "institution": "金融机构名称",
      "account_status": "账户状态",
      "open_date": "开户日期",
      "credit_limit": "信用额度",
      "used_amount": "已用额度",
      "balance": "当前余额",
      "overdue_amount": "逾期金额",
      "overdue_days": "逾期天数",
      "last_payment_date": "最近还款日期"
    }
  ],
  "query_records": [
    {
      "query_date": "查询日期",
      "query_institution": "查询机构",
      "query_reason": "查询原因",
      "query_type": "查询类型（本人查询/机构查询）"
    }
  ],
  "public_records": [
    {
      "record_type": "记录类型",
      "record_date": "记录日期",
      "record_content": "记录内容",
      "status": "状态"
    }
  ],
  "risk_analysis": {
    "risk_level": "风险等级",
    "risk_factors": ["风险因素列表"],
    "suggestions": ["改善建议列表"]
  }
}

分析要求：
1. 仔细识别报告中的所有关键信息，包括个人基本信息、信用摘要、账户详情、查询记录等
2. 对于金额字段，请提取纯数字，去除货币符号和单位
3. 日期格式统一为 YYYY-MM-DD
4. 如果某些信息在报告中不存在或无法识别，请使用 null 值
5. 对于身份证号等敏感信息，请进行适当脱敏处理
6. 特别注意逾期信息、信用评分等关键风险指标

**重要输出要求：**
- 只返回纯JSON格式，不要包含任何markdown代码块标记（如```json或```）
- 不要添加任何注释或解释性文字
- 不要使用 // 或 /* */ 形式的注释
- 确保JSON格式完整且语法正确
- 如果数据量大，请完整提取所有信息，不要省略或截断

请开始分析：
"""

    @staticmethod
    def get_corporate_credit_prompt(company_name: Optional[str] = None) -> str:
        """获取企业征信报告分析提示词"""
        company_hint = f"\n特别关注：请重点分析公司「{company_name}」的相关信息。" if company_name else ""

        return f"""
你是一个专业的企业征信报告分析专家。请仔细分析以下企业征信报告内容，并按照指定的JSON格式提取关键信息。{company_hint}

请提取以下信息并以JSON格式返回：

{{
  "company_info": {{
    "company_name": "公司全称",
    "unified_credit_code": "统一社会信用代码",
    "registration_number": "工商注册号",
    "organization_code": "组织机构代码",
    "legal_representative": "法定代表人",
    "registered_capital": "注册资本",
    "paid_capital": "实缴资本",
    "establishment_date": "成立日期",
    "business_term": "营业期限",
    "registration_authority": "登记机关",
    "business_scope": "经营范围",
    "company_type": "公司类型",
    "industry_category": "行业分类"
  }},
  "credit_summary": {{
    "credit_rating": "信用等级",
    "risk_level": "风险等级",
    "credit_score": "信用评分",
    "total_credit_amount": "授信总额",
    "used_credit_amount": "已用授信额度",
    "available_credit": "可用授信额度",
    "overdue_amount": "逾期金额",
    "guarantee_amount": "对外担保金额",
    "last_update_date": "最后更新日期"
  }},
  "business_info": {{
    "business_status": "经营状态",
    "industry": "所属行业",
    "main_business": "主营业务",
    "annual_revenue": "年营业收入",
    "employee_count": "员工人数",
    "business_address": "经营地址",
    "contact_phone": "联系电话",
    "email": "电子邮箱",
    "website": "公司网站"
  }},
  "financial_info": [
    {{
      "year": "年份",
      "revenue": "营业收入",
      "profit": "净利润",
      "total_assets": "总资产",
      "total_liabilities": "总负债",
      "owner_equity": "所有者权益",
      "current_ratio": "流动比率",
      "debt_ratio": "资产负债率",
      "roe": "净资产收益率"
    }}
  ],
  "credit_records": [
    {{
      "institution": "金融机构",
      "credit_type": "授信类型",
      "credit_amount": "授信金额",
      "used_amount": "已用金额",
      "status": "状态",
      "start_date": "起始日期",
      "end_date": "到期日期",
      "interest_rate": "利率",
      "guarantee_type": "担保方式"
    }}
  ],
  "shareholders_info": [
    {{
      "shareholder_name": "股东名称",
      "shareholder_type": "股东类型",
      "investment_amount": "出资金额",
      "investment_ratio": "出资比例",
      "investment_method": "出资方式"
    }}
  ],
  "management_info": [
    {{
      "name": "姓名",
      "position": "职务",
      "appointment_date": "任职日期"
    }}
  ],
  "legal_records": [
    {{
      "case_type": "案件类型",
      "case_date": "案件日期",
      "case_status": "案件状态",
      "case_amount": "涉案金额",
      "court": "审理法院",
      "case_description": "案件描述"
    }}
  ],
  "risk_analysis": {{
    "overall_risk": "整体风险等级",
    "risk_factors": ["风险因素列表"],
    "warning_signals": ["预警信号列表"],
    "recommendations": ["风险管控建议"]
  }}
}}

分析要求：
1. 仔细识别报告中的所有关键信息，包括企业基本信息、财务状况、信用记录、股东信息等
2. 对于金额字段，请提取纯数字，去除货币符号和单位（如万元、亿元等）
3. 日期格式统一为 YYYY-MM-DD
4. 百分比数据请转换为小数格式（如25%转换为0.25）
5. 如果某些信息在报告中不存在或无法识别，请使用 null 值
6. 特别关注财务指标、信用状况、法律风险等关键信息
7. 对于涉及多个年度的财务数据，请按年份分别提取

**重要输出要求：**
- 只返回纯JSON格式，不要包含任何markdown代码块标记（如```json或```）
- 不要添加任何注释或解释性文字
- 不要使用 // 或 /* */ 形式的注释
- 确保JSON格式完整且语法正确
- 如果数据量大，请完整提取所有信息，不要省略或截断

请开始分析：
"""

    @staticmethod
    def get_data_validation_prompt() -> str:
        """获取数据验证提示词"""
        return """
请验证以下提取的征信数据是否合理和完整：

验证要点：
1. 数据格式是否正确（日期、金额、百分比等）
2. 必要字段是否缺失
3. 数据逻辑是否合理（如已用额度不应超过信用额度）
4. 是否存在明显的提取错误

如果发现问题，请指出具体问题并提供修正建议。
如果数据正常，请回复"数据验证通过"。
"""

    @staticmethod
    def get_risk_assessment_prompt() -> str:
        """获取风险评估提示词"""
        return """
基于提取的征信数据，请进行风险评估分析：

评估维度：
1. 信用风险：基于历史还款记录、逾期情况等
2. 财务风险：基于财务指标、负债情况等
3. 经营风险：基于经营状况、行业特点等
4. 法律风险：基于诉讼记录、行政处罚等

请提供：
1. 整体风险等级（低/中/高）
2. 主要风险因素
3. 风险管控建议
4. 关注要点

请以JSON格式返回风险评估结果。
"""


# 提示词配置实例
prompt_templates = PromptTemplates()
