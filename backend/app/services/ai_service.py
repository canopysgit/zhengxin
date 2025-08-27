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
from app.services.prompt_service import prompt_service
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
            # 清理响应文本
            cleaned_response = self._clean_json_response(response)

            # 解析JSON
            data = json.loads(cleaned_response)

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
            logger.error(f"清理后的响应: {cleaned_response if 'cleaned_response' in locals() else '未清理'}")
            logger.error(f"原始响应: {response}")
            raise AIServiceError(f"AI返回的数据格式无效: {e}")
        except Exception as e:
            logger.error(f"响应解析失败: {e}")
            raise AIServiceError(f"响应解析失败: {e}")

    def _clean_json_response(self, response: str) -> str:
        """
        清理AI响应中的JSON内容

        Args:
            response: 原始响应文本

        Returns:
            清理后的JSON字符串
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

        # 尝试修复常见的JSON格式问题
        json_text = self._fix_json_format(json_text)

        return json_text

    def _fix_json_format(self, json_text: str) -> str:
        """
        修复常见的JSON格式问题，包括处理截断的JSON

        Args:
            json_text: JSON文本

        Returns:
            修复后的JSON文本
        """
        import re
        import json

        # 首先尝试直接解析，如果成功就直接返回
        try:
            json.loads(json_text)
            return json_text
        except json.JSONDecodeError:
            pass

        # 移除多余的逗号（在 } 或 ] 前的逗号）
        json_text = re.sub(r',\s*([}\]])', r'\1', json_text)

        # 再次尝试解析
        try:
            json.loads(json_text)
            return json_text
        except json.JSONDecodeError as e:
            # 如果是截断问题，尝试智能修复
            return self._fix_truncated_json(json_text, e)

    def _fix_truncated_json(self, json_text: str, error: Exception) -> str:
        """
        修复被截断的JSON

        Args:
            json_text: 被截断的JSON文本
            error: JSON解析错误

        Returns:
            修复后的JSON文本
        """
        import re
        import json

        # 尝试找到最后一个完整的结构
        lines = json_text.split('\n')

        # 从后往前查找，移除不完整的行
        for i in range(len(lines) - 1, -1, -1):
            # 尝试构建到当前行的JSON
            partial_json = '\n'.join(lines[:i+1])

            # 检查是否在数组或对象中
            open_braces = partial_json.count('{')
            close_braces = partial_json.count('}')
            open_brackets = partial_json.count('[')
            close_brackets = partial_json.count(']')

            # 如果当前行看起来是不完整的（比如只有部分字符串），跳过
            current_line = lines[i].strip()
            if current_line and not current_line.endswith((',', '}', ']', '"')):
                continue

            # 尝试闭合JSON结构
            test_json = partial_json

            # 添加缺少的闭合括号
            if open_brackets > close_brackets:
                test_json += ']' * (open_brackets - close_brackets)

            if open_braces > close_braces:
                test_json += '}' * (open_braces - close_braces)

            # 测试是否能解析
            try:
                json.loads(test_json)
                return test_json
            except json.JSONDecodeError:
                continue

        # 如果上述方法都失败，尝试简单的括号平衡
        open_braces = json_text.count('{')
        close_braces = json_text.count('}')
        open_brackets = json_text.count('[')
        close_brackets = json_text.count(']')

        # 添加缺少的闭合括号
        if open_braces > close_braces:
            json_text += '}' * (open_braces - close_braces)

        if open_brackets > close_brackets:
            json_text += ']' * (open_brackets - close_brackets)

        # 最后一次尝试解析
        try:
            json.loads(json_text)
            return json_text
        except json.JSONDecodeError:
            # 如果仍然失败，返回原始文本，让上层处理错误
            return json_text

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
            required_fields = ["report_number", "report_time", "name", "unsettled_credit_info"]
        else:  # 企业征信
            required_fields = ["company_name", "report_time", "unsettled_loans", "discounting", "bank_guarantees_and_other"]

        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            raise ValueError(f"缺少必需字段: {missing_fields}")

        # 对个人征信进行更详细的验证
        if report_type == ReportType.PERSONAL:
            unsettled_info = data.get("unsettled_credit_info", {})
            required_sections = ["unsettled_loans", "unsettled_credit_lines", "other_unsettled_business", "guarantee_responsibilities"]
            missing_sections = [section for section in required_sections if section not in unsettled_info]
            if missing_sections:
                raise ValueError(f"unsettled_credit_info缺少必需部分: {missing_sections}")

        # 对企业征信进行更详细的验证
        elif report_type == ReportType.CORPORATE:
            unsettled_loans = data.get("unsettled_loans", {})
            required_loan_sections = ["short_term_loans", "long_term_loans", "credit_lines"]
            missing_loan_sections = [section for section in required_loan_sections if section not in unsettled_loans]
            if missing_loan_sections:
                raise ValueError(f"unsettled_loans缺少必需部分: {missing_loan_sections}")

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
        try:
            if report_type == ReportType.PERSONAL:
                return prompt_service.get_prompt("personal")
            else:
                return prompt_service.get_prompt("enterprise")
        except Exception as e:
            logger.error(f"获取提示词失败: {e}")
            raise AIServiceError(f"获取提示词失败: {e}")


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
