"""
征信报告处理工具 - 数据模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ReportType(str, Enum):
    """报告类型枚举"""
    PERSONAL = "personal"
    CORPORATE = "corporate"


class ProcessingStatus(str, Enum):
    """处理状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExtractionQuality(str, Enum):
    """提取质量等级"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    FAILED = "failed"


class FileValidationResult(BaseModel):
    """文件验证结果"""
    filename: str
    size_bytes: int
    size_mb: float
    page_count: Optional[int] = None
    status: str
    message: str


class ExtractionMetrics(BaseModel):
    """文本提取指标"""
    char_count: int
    line_count: int
    word_count: int
    chinese_ratio: float
    whitespace_ratio: float


class ExtractionQualityAssessment(BaseModel):
    """文本提取质量评估"""
    score: int = Field(..., ge=0, le=100, description="质量评分 (0-100)")
    level: ExtractionQuality
    metrics: ExtractionMetrics
    issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)


class ExtractionMethodResult(BaseModel):
    """提取方法结果"""
    text_length: int
    success: bool


class PDFExtractionResult(BaseModel):
    """PDF文本提取结果"""
    filename: str
    page_count: int
    extraction_methods: Dict[str, ExtractionMethodResult]
    extracted_text: str
    text_length: int
    extraction_quality: ExtractionQualityAssessment
    status: str
    message: str
    file_index: Optional[int] = None
    processing_order: Optional[int] = None


class BatchProcessingSummary(BaseModel):
    """批量处理摘要"""
    total_files: int
    successful_files: int
    failed_files: int
    total_size_mb: float
    success_rate: float


class BatchProcessingResult(BaseModel):
    """批量处理结果"""
    batch_summary: BatchProcessingSummary
    results: List[PDFExtractionResult]
    status: str
    message: str


class ProcessingTask(BaseModel):
    """处理任务"""
    task_id: str
    batch_id: str
    report_type: ReportType
    filename: str
    status: ProcessingStatus
    progress: int = Field(default=0, ge=0, le=100)
    message: str = ""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    error_message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None


class BatchTask(BaseModel):
    """批次任务"""
    batch_id: str
    report_type: ReportType
    total_files: int
    completed_files: int = 0
    failed_files: int = 0
    status: ProcessingStatus = ProcessingStatus.PENDING
    progress: int = Field(default=0, ge=0, le=100)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    estimated_completion_time: Optional[str] = None
    tasks: List[ProcessingTask] = Field(default_factory=list)


class SystemInfo(BaseModel):
    """系统信息"""
    name: str
    version: str
    environment: str


class UploadLimits(BaseModel):
    """上传限制信息"""
    max_file_size_mb: float
    max_batch_size_mb: float
    max_files_per_batch: int
    supported_formats: List[str]
    processing_time_per_file: str


class AIProvider(BaseModel):
    """AI服务提供商"""
    name: str
    priority: int
    available: bool


class SupportedReportType(BaseModel):
    """支持的报告类型"""
    type: str
    name: str
    description: str


class SystemInfoResponse(BaseModel):
    """系统信息响应"""
    system: SystemInfo
    upload_limits: UploadLimits
    ai_providers: List[AIProvider]
    supported_report_types: List[SupportedReportType]


class HealthCheckResponse(BaseModel):
    """健康检查响应"""
    status: str
    timestamp: str
    version: str
    environment: str
    services: Dict[str, str]


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str
    message: str
    detail: Optional[str] = None
    timestamp: Optional[str] = None


# AI服务相关模型
class AIExtractionResult(BaseModel):
    """AI提取结果"""
    status: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None
    model_used: Optional[str] = None
    timestamp: str


class PersonalCreditBasicInfo(BaseModel):
    """个人征信基本信息"""
    name: Optional[str] = None
    id_number: Optional[str] = None
    report_date: Optional[str] = None
    report_number: Optional[str] = None


class PersonalCreditSummary(BaseModel):
    """个人征信摘要"""
    credit_score: Optional[str] = None
    credit_level: Optional[str] = None
    total_accounts: Optional[int] = None
    overdue_accounts: Optional[int] = None


class PersonalAccountInfo(BaseModel):
    """个人账户信息"""
    account_type: Optional[str] = None
    institution: Optional[str] = None
    account_status: Optional[str] = None
    credit_limit: Optional[float] = None
    balance: Optional[float] = None
    overdue_amount: Optional[float] = None


class PersonalQueryRecord(BaseModel):
    """个人查询记录"""
    query_date: Optional[str] = None
    query_institution: Optional[str] = None
    query_reason: Optional[str] = None


class PersonalCreditData(BaseModel):
    """个人征信数据"""
    basic_info: PersonalCreditBasicInfo
    credit_summary: PersonalCreditSummary
    account_info: List[PersonalAccountInfo]
    query_records: List[PersonalQueryRecord]


class CompanyInfo(BaseModel):
    """企业基本信息"""
    company_name: Optional[str] = None
    unified_credit_code: Optional[str] = None
    registration_number: Optional[str] = None
    legal_representative: Optional[str] = None
    registered_capital: Optional[str] = None
    establishment_date: Optional[str] = None
    business_scope: Optional[str] = None


class CorporateCreditSummary(BaseModel):
    """企业征信摘要"""
    credit_rating: Optional[str] = None
    risk_level: Optional[str] = None
    total_credit_amount: Optional[float] = None
    used_credit_amount: Optional[float] = None
    overdue_amount: Optional[float] = None


class BusinessInfo(BaseModel):
    """企业经营信息"""
    industry: Optional[str] = None
    business_status: Optional[str] = None
    annual_revenue: Optional[float] = None
    employee_count: Optional[int] = None
    main_business: Optional[str] = None


class FinancialInfo(BaseModel):
    """财务信息"""
    year: Optional[str] = None
    revenue: Optional[float] = None
    profit: Optional[float] = None
    assets: Optional[float] = None
    liabilities: Optional[float] = None


class CreditRecord(BaseModel):
    """授信记录"""
    institution: Optional[str] = None
    credit_type: Optional[str] = None
    credit_amount: Optional[float] = None
    status: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class CorporateCreditData(BaseModel):
    """企业征信数据"""
    company_info: CompanyInfo
    credit_summary: CorporateCreditSummary
    business_info: BusinessInfo
    financial_info: List[FinancialInfo]
    credit_records: List[CreditRecord]


class AIServiceTestResult(BaseModel):
    """AI服务测试结果"""
    status: str
    message: str
    model: Optional[str] = None
    response: Optional[str] = None
    timestamp: str


# 新的个人征信数据模型（按照提示词要求）

class CreditSummary(BaseModel):
    """信贷摘要"""
    total_items_in_report: int = 0
    extracted_unsettled_with_balance: int = 0
    extracted_unsettled_zero_balance: int = 0
    identified_settled: int = 0
    verification_status: str = "待核验"


class GuaranteeSummary(BaseModel):
    """担保责任摘要"""
    total_items_in_report: int = 0
    extracted_count: int = 0
    verification_status: str = "待核验"


class UnsettledLoanRecord(BaseModel):
    """未结清贷款记录"""
    lending_institution: Optional[str] = None
    loan_type: Optional[str] = None
    issue_date: Optional[str] = None
    due_date: Optional[str] = None
    loan_amount_in_yuan: Optional[float] = None
    balance_in_yuan: Optional[float] = None
    currency: Optional[str] = "人民币"


class UnsettledCreditLineRecord(BaseModel):
    """未结清授信记录"""
    lending_institution: Optional[str] = None
    credit_line_type: Optional[str] = None
    expiry_date: Optional[str] = None
    credit_limit_in_yuan: Optional[float] = None
    balance_in_yuan: Optional[float] = None
    currency: Optional[str] = "人民币"


class OtherBusinessRecord(BaseModel):
    """其他业务记录"""
    lending_institution: Optional[str] = None
    business_type: Optional[str] = None
    issue_date: Optional[str] = None
    due_date: Optional[str] = None
    total_amount_in_yuan: Optional[float] = None
    balance_in_yuan: Optional[float] = None
    currency: Optional[str] = "人民币"


class GuaranteeResponsibilityRecord(BaseModel):
    """相关还款责任记录"""
    responsibility_type: Optional[str] = None
    guaranteed_entity: Optional[str] = None
    lending_institution: Optional[str] = None
    guaranteed_amount_in_yuan: Optional[float] = None
    loan_balance_in_yuan: Optional[float] = None
    contract_id: Optional[str] = None


class UnsettledLoans(BaseModel):
    """未结清贷款"""
    summary: CreditSummary
    records: List[UnsettledLoanRecord] = Field(default_factory=list)


class UnsettledCreditLines(BaseModel):
    """未结清授信"""
    summary: CreditSummary
    records: List[UnsettledCreditLineRecord] = Field(default_factory=list)


class OtherUnsettledBusiness(BaseModel):
    """其他未结清业务"""
    summary: CreditSummary
    records: List[OtherBusinessRecord] = Field(default_factory=list)


class GuaranteeResponsibilities(BaseModel):
    """相关还款责任"""
    summary: GuaranteeSummary
    records: List[GuaranteeResponsibilityRecord] = Field(default_factory=list)


class UnsettledCreditInfo(BaseModel):
    """未结清信贷信息"""
    unsettled_loans: UnsettledLoans
    unsettled_credit_lines: UnsettledCreditLines
    other_unsettled_business: OtherUnsettledBusiness
    guarantee_responsibilities: GuaranteeResponsibilities


class PersonalCreditData(BaseModel):
    """个人征信数据（新格式）"""
    report_number: str
    report_time: str
    name: str
    unsettled_credit_info: UnsettledCreditInfo


# 企业征信数据模型（新格式）

class ShortTermLoan(BaseModel):
    """短期借款记录"""
    lending_institution: str
    account_number: str
    balance_in_ten_thousand_yuan: float
    due_date: str


class LongTermLoan(BaseModel):
    """中长期借款记录"""
    lending_institution: str
    account_number: str
    balance_in_ten_thousand_yuan: float
    due_date: str


class CreditLine(BaseModel):
    """授信记录"""
    lending_institution: str
    lending_number: str
    balance_in_ten_thousand_yuan: float
    due_date: str


class DiscountingRecord(BaseModel):
    """贴现记录"""
    lending_institution: str
    five_category_classification: str
    account_count: int
    discount_amount_in_ten_thousand_yuan: float


class BankGuaranteeRecord(BaseModel):
    """银行保函及其他业务记录"""
    lending_institution: str
    business_type: str
    five_category_classification: str
    account_count: int
    advance_payment_indicator: str


class ShortTermLoans(BaseModel):
    """短期借款"""
    count: int
    loans: List[ShortTermLoan] = Field(default_factory=list)


class LongTermLoans(BaseModel):
    """中长期借款"""
    count: int
    loans: List[LongTermLoan] = Field(default_factory=list)


class CreditLines(BaseModel):
    """授信信息"""
    count: int
    lines: List[CreditLine] = Field(default_factory=list)


class UnsettledLoansEnterprise(BaseModel):
    """企业未结清贷款"""
    short_term_loans: ShortTermLoans
    long_term_loans: LongTermLoans
    credit_lines: CreditLines


class Discounting(BaseModel):
    """贴现"""
    count: int
    records: List[DiscountingRecord] = Field(default_factory=list)


class BankGuaranteesAndOther(BaseModel):
    """银行保函及其他业务"""
    count: int
    records: List[BankGuaranteeRecord] = Field(default_factory=list)


class EnterpriseCreditData(BaseModel):
    """企业征信数据（新格式）"""
    company_name: str
    report_time: str
    unsettled_loans: UnsettledLoansEnterprise
    discounting: Discounting
    bank_guarantees_and_other: BankGuaranteesAndOther
