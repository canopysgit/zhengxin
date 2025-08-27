#!/usr/bin/env python3
"""
测试JSON清理功能
"""

import sys
import os
sys.path.append('backend')

# 模拟AI返回的有问题的JSON响应 - 基于实际日志
problematic_json_1 = '''```json
{
  "basic_info": {
    "name": "武学军",
    "id_number": "15010219790919****",
    "report_date": "2025-01-07",
    "report_number": "2025010716005275687159",
    "query_reason": null
  },
  "credit_summary": {
    "credit_score": null,
    "credit_level": null,
    "total_accounts": 41,
    "normal_accounts": 21,
    "overdue_accounts": 0,
    "closed_accounts": 20
  },
  "account_info": [
    {
      "account_type": "信用卡",
      "institution": "中信银行股份有限公司信用卡中心",
      "account_status": "正常",
      "open_date": "2007-11-14",
      "credit_limit": 10000,
      "used_amount": 0,
      "balance": 0,
      "overdue_amount": null,
      "overdue_days": null,
      "last_payment_date": null
    },
    {
      "account_type": "信用卡",
      "institution": "中国工商银行股份有限公司北京市分行",
      "account_status": "正常",
      "open_date": "2008-09-26",
      "credit_limit": 20000,
      "used_amount": 0,
      "balance": 0,
      "overdue_amount": null,
      "overdue_days": null,
      "last_payment_date": null
    }
    // ... 其他账户信息（由于篇幅限制，省略了其他账户信息的提取，实际应用中需要完整提取）
  ],
  "query_records": [
    {
      "query_date": "2025-01-07",
      "query_institution": "远东宏信普惠融资租赁（天津）有限公司",
      "query_reason": "法人代表、负责人、高管等资信审查",
      "query_type": "机构查询"
    }
    // ... 其他查询记录（由于篇幅限制，省略了其他查询记录的提取，实际应用中需要完整提取）
  ],
  "public_records": [],
  "risk_analysis": {
    "risk_level": null,
    "risk_factors": [],
    "suggestions": []
  }
}
```'''

# 模拟另一种问题格式 - 缺少逗号
problematic_json_2 = '''```json
{
  "basic_info": {
    "name": "武学军",
    "id_number": "15010219790919****",
    "report_date": "2025-01-07",
    "report_number": "2025010716005275687159",
    "query_reason": null
  },
  "account_info": [
    {
      "account_type": "信用卡",
      "institution": "中信银行股份有限公司信用卡中心",
      "account_status": "正常",
      "open_date": "2007-11-14",
      "credit_limit": 10000,
      "used_amount": 0,
      "balance": 0,
      "overdue_amount": null,
      "overdue_days": null,
      "last_payment_date": null
    },
        {
      "account_type": "贷款",
      "institution": "中国工商银行股份有限公司北京市分行",
      "account_status": "正常",
      "open_date": "2016-01-19",
      "credit_limit": 800000,
      "used_amount": null,
      "balance": 524707,
      "overdue_amount": null,
      "overdue_days": null,
      "last_payment_date": null
    },
{
      "account_type": "信用卡",
      "institution": "中国工商银行股份有限公司北京市分行",
      "account_status": "已销户",
      "open_date": "2009-05-08",
      "credit_limit": null,
      "used_amount": null,
      "balance": null,
      "overdue_amount": null,
      "overdue_days": null,
      "last_payment_date": null
    },
  ]
}
```'''

def clean_json_response(response: str) -> str:
    """
    清理AI响应中的JSON内容
    """
    import re

    # 移除markdown代码块标记
    response = re.sub(r'```json\s*', '', response)
    response = re.sub(r'```\s*$', '', response)

    # 提取JSON部分
    json_start = response.find('{')
    json_end = response.rfind('}') + 1

    if json_start == -1 or json_end == 0:
        raise ValueError("响应中未找到有效的JSON格式")

    json_text = response[json_start:json_end]

    # 移除注释，但保留JSON结构
    # 使用正则表达式移除 // 注释
    json_text = re.sub(r'//.*$', '', json_text, flags=re.MULTILINE)

    # 修复JSON格式
    json_text = fix_json_format(json_text)

    return json_text

def fix_json_format(json_text: str) -> str:
    """
    修复常见的JSON格式问题
    """
    import re

    # 移除多余的逗号（在 } 或 ] 前的逗号）
    json_text = re.sub(r',\s*([}\]])', r'\1', json_text)

    # 处理不完整的JSON
    lines = json_text.split('\n')
    fixed_lines = []
    brace_count = 0
    bracket_count = 0

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # 不要随意移除逗号，只在特定情况下处理

        # 计算括号平衡
        brace_count += line.count('{') - line.count('}')
        bracket_count += line.count('[') - line.count(']')

        fixed_lines.append(line)

        # 如果括号已经平衡，可能已经到了完整的JSON结尾
        if brace_count == 0 and bracket_count == 0 and line.endswith('}'):
            break

    json_text = '\n'.join(fixed_lines)

    # 最终确保括号平衡
    open_braces = json_text.count('{')
    close_braces = json_text.count('}')
    open_brackets = json_text.count('[')
    close_brackets = json_text.count(']')

    # 如果缺少闭合括号，尝试添加
    if open_braces > close_braces:
        json_text += '}' * (open_braces - close_braces)

    if open_brackets > close_brackets:
        json_text += ']' * (open_brackets - close_brackets)

    return json_text

def test_json_cleaning():
    """测试JSON清理功能"""
    test_cases = [
        ("测试案例1 - 带注释的JSON", problematic_json_1),
        ("测试案例2 - 格式问题的JSON", problematic_json_2)
    ]

    success_count = 0

    for test_name, test_json in test_cases:
        print(f"\n{'='*60}")
        print(f"{test_name}")
        print('='*60)

        try:
            print("原始响应:")
            print(test_json[:500] + "..." if len(test_json) > 500 else test_json)
            print("\n" + "-"*40 + "\n")

            # 测试清理功能
            cleaned_json = clean_json_response(test_json)

            print("清理后的JSON:")
            print(cleaned_json[:500] + "..." if len(cleaned_json) > 500 else cleaned_json)
            print("\n" + "-"*40 + "\n")

            # 尝试解析
            import json
            data = json.loads(cleaned_json)

            print("✅ JSON解析成功!")
            print("提取的数据结构:")
            for key in data.keys():
                print(f"  - {key}: {type(data[key])}")

            success_count += 1

        except Exception as e:
            print(f"❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n{'='*60}")
    print(f"测试结果: {success_count}/{len(test_cases)} 成功")
    print('='*60)

    return success_count == len(test_cases)

if __name__ == "__main__":
    test_json_cleaning()
