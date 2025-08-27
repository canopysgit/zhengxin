"""
飞书API集成服务
"""
import json
import asyncio
import aiohttp
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class FeishuServiceError(Exception):
    """飞书服务异常"""
    pass


class FeishuService:
    """飞书API服务"""

    def __init__(self):
        # 飞书配置信息（从油猴脚本中获取）
        self.app_id = "cli_a8cd1d55e7f7901c"
        self.app_secret = "mzCZdAxwQLVwkt8lOpG3Ib4e1kZ7Tcdl"
        self.app_token = "OJHTbcz95ad2q3szuWJcCRJLnCb"
        self.table_id = "tbliPO5u586c362N"

        # 字段映射
        self.company_col = "company"
        self.json_col = "JSON"

        # Token缓存
        self._cached_token = None
        self._token_expire = datetime.now()

        # API基础URL
        self.base_url = "https://open.feishu.cn/open-apis"

    async def get_tenant_access_token(self) -> str:
        """
        获取tenant_access_token

        Returns:
            访问令牌
        """
        # 检查缓存的token是否有效
        if self._cached_token and datetime.now() < self._token_expire:
            return self._cached_token

        try:
            url = f"{self.base_url}/auth/v3/tenant_access_token/internal"
            payload = {
                "app_id": self.app_id,
                "app_secret": self.app_secret
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    data = await response.json()

                    if data.get("code") == 0:
                        self._cached_token = data["tenant_access_token"]
                        # 设置过期时间（提前5分钟过期）
                        expire_seconds = data.get("expire", 7200) - 300
                        self._token_expire = datetime.now() + timedelta(seconds=expire_seconds)

                        logger.info("飞书token获取成功")
                        return self._cached_token
                    else:
                        raise FeishuServiceError(f"获取token失败: {data.get('code')} - {data.get('msg')}")

        except Exception as e:
            logger.error(f"获取飞书token失败: {e}")
            raise FeishuServiceError(f"获取飞书token失败: {e}")

    async def create_record(self, credit_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        在飞书多维表格中创建新记录

        Args:
            credit_data: 征信数据

        Returns:
            创建的记录信息
        """
        try:
            # 获取访问令牌
            token = await self.get_tenant_access_token()

            # 提取公司名称
            company_name = self._extract_company_name(credit_data)

            # 构建记录数据
            record_data = {
                "fields": {
                    self.company_col: company_name,
                    self.json_col: json.dumps(credit_data, ensure_ascii=False, indent=2)
                }
            }

            # 调用创建记录API
            url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{self.table_id}/records"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=utf-8"
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json=record_data,
                    headers=headers
                ) as response:
                    data = await response.json()

                    if data.get("code") == 0:
                        logger.info(f"飞书记录创建成功，公司: {company_name}")
                        return {
                            "success": True,
                            "record_id": data["data"]["record"]["record_id"],
                            "company_name": company_name,
                            "message": "记录创建成功"
                        }
                    else:
                        raise FeishuServiceError(f"创建记录失败: {data.get('code')} - {data.get('msg')}")

        except Exception as e:
            logger.error(f"创建飞书记录失败: {e}")
            raise FeishuServiceError(f"创建飞书记录失败: {e}")

    def _extract_company_name(self, credit_data: Dict[str, Any]) -> str:
        """
        从征信数据中提取公司名称

        Args:
            credit_data: 征信数据

        Returns:
            公司名称
        """
        # 企业征信数据
        if "company_name" in credit_data:
            return credit_data["company_name"]

        # 个人征信数据
        if "name" in credit_data:
            return credit_data["name"]

        # 兜底情况
        return "未知"

    async def test_connection(self) -> Dict[str, Any]:
        """
        测试飞书API连接

        Returns:
            测试结果
        """
        try:
            token = await self.get_tenant_access_token()

            return {
                "status": "success",
                "message": "飞书API连接正常",
                "token_available": bool(token),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"飞书API连接测试失败: {e}")
            return {
                "status": "error",
                "message": f"飞书API连接失败: {e}",
                "timestamp": datetime.now().isoformat()
            }


# 创建全局飞书服务实例
feishu_service = FeishuService()
