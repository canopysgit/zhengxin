#!/usr/bin/env python3
"""
创建一个测试用的PDF文件，模拟征信报告内容
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

def create_test_pdf():
    """创建测试PDF文件"""
    filename = "test_personal_credit_report.pdf"
    
    # 创建PDF
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # 添加标题
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 100, "Personal Credit Report")
    c.drawString(100, height - 120, "个人征信报告")
    
    # 添加基本信息
    c.setFont("Helvetica", 12)
    y_position = height - 160
    
    basic_info = [
        "姓名: 张三",
        "身份证号: 110101199001011234",
        "查询时间: 2024-08-25",
        "报告编号: CR202408250001",
        "",
        "信用摘要:",
        "- 信用卡账户数: 3",
        "- 贷款账户数: 1", 
        "- 逾期记录: 0",
        "- 查询记录: 5次",
        "",
        "账户信息:",
        "1. 招商银行信用卡",
        "   额度: 50,000元",
        "   余额: 5,000元",
        "   状态: 正常",
        "",
        "2. 建设银行信用卡", 
        "   额度: 30,000元",
        "   余额: 0元",
        "   状态: 正常",
        "",
        "3. 工商银行房贷",
        "   贷款金额: 1,000,000元",
        "   余额: 800,000元",
        "   状态: 正常",
        "",
        "查询记录:",
        "2024-08-20 招商银行 信用卡审批",
        "2024-07-15 建设银行 贷后管理",
        "2024-06-10 工商银行 贷后管理",
    ]
    
    for line in basic_info:
        c.drawString(100, y_position, line)
        y_position -= 20
        
        # 如果页面空间不够，创建新页面
        if y_position < 100:
            c.showPage()
            c.setFont("Helvetica", 12)
            y_position = height - 100
    
    # 保存PDF
    c.save()
    print(f"测试PDF文件已创建: {filename}")
    return filename

if __name__ == "__main__":
    try:
        filename = create_test_pdf()
        print(f"✅ 成功创建测试PDF: {filename}")
    except ImportError:
        print("❌ 需要安装reportlab库: pip install reportlab")
    except Exception as e:
        print(f"❌ 创建PDF失败: {e}")
