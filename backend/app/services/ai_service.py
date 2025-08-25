"""
征信报告处理工具 - AI API调用服务
"""
import json
import logging
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from app.config.settings import get_settings
from app.config.prompts import prompt_templates
from app.models.schemas import ReportType

logger = logging.getLogger(__name__)
settings = get_settings()


class AIServiceError(Exception):
    """AI服务异常"""
    pass


class AIService:
    """AI服务调用类"""

    def __init__(self):
        """初始化AI服务"""
        self.settings = get_settings()
        self._initialize_gemini()
        logger.info("AI服务初始化完成")

    def _initialize_gemini(self):
        """初始化Gemini API"""
        if not self.settings.GEMINI_API_KEY:
            logger.warning("Gemini API密钥未配置")
            return

        try:
            genai.configure(api_key=self.settings.GEMINI_API_KEY)

            # 配置模型
            self.model = genai.GenerativeModel(
                model_name="gemini-1.5-pro",
                generation_config={
                    "temperature": 0.1,  # 降低随机性，提高一致性
                    "top_p": 0.8,
                    "top_k": 40,
                    "max_output_tokens": 8192,
                },
                safety_settings={
                    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                }
            )

            logger.info("Gemini API初始化成功")

        except Exception as e:
            logger.error(f"Gemini API初始化失败: {e}")
            raise AIServiceError(f"Gemini API初始化失败: {e}")

    async def extract_credit_data(
        self,
        pdf_text: str,
        report_type: ReportType,
        company_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        从PDF文本中提取征信数据

        Args:
            pdf_text: PDF提取的文本内容
            report_type: 报告类型（个人/企业）
            company_name: 公司名称（企业征信时使用）

        Returns:
            提取的结构化数据
        """
        try:
            # 获取对应的提示词
            prompt = self._get_prompt(report_type, company_name)

            # 构建完整的输入
            full_prompt = f"{prompt}\n\n以下是需要分析的征信报告内容：\n\n{pdf_text}"

            logger.info(f"开始调用Gemini API提取{report_type.value}征信数据")

            # 调用Gemini API
            response = await self._call_gemini_api(full_prompt)

            # 解析和验证响应
            extracted_data = self._parse_and_validate_response(response, report_type)

            logger.info(f"{report_type.value}征信数据提取成功")
            return extracted_data

        except Exception as e:
            logger.error(f"提取征信数据失败: {e}")
            raise AIServiceError(f"提取征信数据失败: {e}")

    async def _call_gemini_api(self, prompt: str) -> str:
        """
        调用Gemini API

        Args:
            prompt: 输入提示词

        Returns:
            API响应文本
        """
        try:
            # 使用异步方式调用API
            response = await asyncio.wait_for(
                asyncio.to_thread(self.model.generate_content, prompt),
                timeout=self.settings.AI_REQUEST_TIMEOUT
            )

            if not response.text:
                raise AIServiceError("Gemini API返回空响应")

            return response.text.strip()

        except asyncio.TimeoutError:
            raise AIServiceError(f"Gemini API调用超时（{self.settings.AI_REQUEST_TIMEOUT}秒）")
        except Exception as e:
            logger.error(f"Gemini API调用失败: {e}")
            raise AIServiceError(f"Gemini API调用失败: {e}")

    def _parse_and_validate_response(self, response: str, report_type: ReportType) -> Dict[str, Any]:
        """
        解析和验证API响应

        Args:
            response: API响应文本
            report_type: 报告类型

        Returns:
            解析后的数据
        """
        try:
            # 尝试提取JSON部分
            json_start = response.find('{')
            json_end = response.rfind('}') + 1

            if json_start == -1 or json_end == 0:
                raise ValueError("响应中未找到有效的JSON格式")

            json_text = response[json_start:json_end]

            # 解析JSON
            data = json.loads(json_text)

            # 验证数据结构
            self._validate_extracted_data(data, report_type)

            # 添加元数据
            data["_metadata"] = {
                "extraction_time": datetime.now().isoformat(),
                "report_type": report_type.value,
                "ai_model": "gemini-1.5-pro",
                "data_version": "1.0"
            }

            return data

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
            logger.error(f"原始响应: {response}")
            raise AIServiceError(f"AI返回的数据格式无效: {e}")
        except Exception as e:
            logger.error(f"响应解析失败: {e}")
            raise AIServiceError(f"响应解析失败: {e}")

    def _validate_extracted_data(self, data: Dict[str, Any], report_type: ReportType):
        """
        验证提取的数据结构

        Args:
            data: 提取的数据
            report_type: 报告类型
        """
        if not isinstance(data, dict):
            raise ValueError("提取的数据必须是字典格式")

        # 根据报告类型验证必需字段
        if report_type == ReportType.PERSONAL:
            required_fields = ["basic_info", "credit_summary", "account_info"]
        else:  # 企业征信
            required_fields = ["company_info", "credit_summary", "business_info"]

        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            raise ValueError(f"缺少必需字段: {missing_fields}")

        logger.info(f"数据验证通过，包含字段: {list(data.keys())}")

    def _get_prompt(self, report_type: ReportType, company_name: Optional[str] = None) -> str:
        """
        获取对应类型的提示词

        Args:
            report_type: 报告类型
            company_name: 公司名称（企业征信时使用）

        Returns:
            提示词文本
        """
        if report_type == ReportType.PERSONAL:
            return prompt_templates.get_personal_credit_prompt()
        else:
            return prompt_templates.get_corporate_credit_prompt(company_name)


    async def test_connection(self) -> Dict[str, Any]:
        """
        测试AI服务连接

        Returns:
            测试结果
        """
        try:
            test_prompt = "请回复'连接正常'来确认API可用性。"

            response = await self._call_gemini_api(test_prompt)

            return {
                "status": "success",
                "message": "AI服务连接正常",
                "model": "gemini-1.5-pro",
                "response": response,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"AI服务连接测试失败: {e}")
            return {
                "status": "error",
                "message": f"AI服务连接失败: {e}",
                "timestamp": datetime.now().isoformat()
            }


# 创建全局AI服务实例
ai_service = AIService()
