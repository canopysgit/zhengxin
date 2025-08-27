"""
提示词管理服务
负责加载和管理不同类型征信报告的提示词
"""

import os
from pathlib import Path
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

class PromptService:
    """提示词管理服务"""
    
    def __init__(self):
        self.prompts_dir = Path(__file__).parent.parent.parent / "prompts"
        self._prompts_cache: Dict[str, str] = {}
        self._ensure_prompts_dir()
    
    def _ensure_prompts_dir(self):
        """确保提示词目录存在"""
        if not self.prompts_dir.exists():
            self.prompts_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"创建提示词目录: {self.prompts_dir}")
    
    def get_prompt(self, report_type: str, force_reload: bool = False) -> str:
        """
        获取指定类型的提示词
        
        Args:
            report_type: 报告类型 ('personal' 或 'enterprise')
            force_reload: 是否强制重新加载
            
        Returns:
            提示词内容
            
        Raises:
            FileNotFoundError: 提示词文件不存在
            ValueError: 不支持的报告类型
        """
        if report_type not in ['personal', 'enterprise']:
            raise ValueError(f"不支持的报告类型: {report_type}")
        
        # 如果缓存中有且不强制重新加载，直接返回
        if not force_reload and report_type in self._prompts_cache:
            return self._prompts_cache[report_type]
        
        # 从文件加载提示词
        prompt_file = self.prompts_dir / f"{report_type}.txt"
        
        if not prompt_file.exists():
            raise FileNotFoundError(f"提示词文件不存在: {prompt_file}")
        
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                prompt_content = f.read().strip()
            
            # 更新缓存
            self._prompts_cache[report_type] = prompt_content
            logger.info(f"成功加载{report_type}提示词，长度: {len(prompt_content)}")
            
            return prompt_content
            
        except Exception as e:
            logger.error(f"加载提示词文件失败 {prompt_file}: {e}")
            raise
    
    def reload_prompt(self, report_type: str) -> str:
        """
        重新加载指定类型的提示词
        
        Args:
            report_type: 报告类型
            
        Returns:
            提示词内容
        """
        return self.get_prompt(report_type, force_reload=True)
    
    def reload_all_prompts(self) -> Dict[str, str]:
        """
        重新加载所有提示词
        
        Returns:
            所有提示词的字典
        """
        result = {}
        for report_type in ['personal', 'enterprise']:
            try:
                result[report_type] = self.reload_prompt(report_type)
            except Exception as e:
                logger.error(f"重新加载{report_type}提示词失败: {e}")
                result[report_type] = None
        
        return result
    
    def list_available_prompts(self) -> list:
        """
        列出所有可用的提示词文件
        
        Returns:
            可用提示词类型列表
        """
        available = []
        for prompt_file in self.prompts_dir.glob("*.txt"):
            report_type = prompt_file.stem
            if report_type in ['personal', 'enterprise']:
                available.append(report_type)
        
        return available
    
    def update_personal_prompt(self, content: str) -> bool:
        """
        更新个人征信提示词

        Args:
            content: 新的提示词内容

        Returns:
            是否更新成功
        """
        try:
            prompt_file = self.prompts_dir / "personal.txt"
            with open(prompt_file, 'w', encoding='utf-8') as f:
                f.write(content)

            # 重新加载到缓存
            self._prompts_cache['personal'] = content
            logger.info("个人征信提示词更新成功")
            return True
        except Exception as e:
            logger.error(f"更新个人征信提示词失败: {e}")
            return False

    def update_enterprise_prompt(self, content: str) -> bool:
        """
        更新企业征信提示词

        Args:
            content: 新的提示词内容

        Returns:
            是否更新成功
        """
        try:
            prompt_file = self.prompts_dir / "enterprise.txt"
            with open(prompt_file, 'w', encoding='utf-8') as f:
                f.write(content)

            # 重新加载到缓存
            self._prompts_cache['enterprise'] = content
            logger.info("企业征信提示词更新成功")
            return True
        except Exception as e:
            logger.error(f"更新企业征信提示词失败: {e}")
            return False

    def reload_prompts(self) -> bool:
        """
        重新加载所有提示词

        Returns:
            是否重载成功
        """
        try:
            self._prompts_cache.clear()
            # 重新加载所有提示词
            self.get_prompt('personal')
            self.get_prompt('enterprise')
            logger.info("所有提示词重载成功")
            return True
        except Exception as e:
            logger.error(f"重载提示词失败: {e}")
            return False

    def get_prompt_info(self, report_type: str) -> Dict[str, any]:
        """
        获取提示词信息

        Args:
            report_type: 报告类型

        Returns:
            提示词信息字典
        """
        prompt_file = self.prompts_dir / f"{report_type}.txt"
        
        if not prompt_file.exists():
            return {
                "exists": False,
                "file_path": str(prompt_file),
                "size": 0,
                "modified_time": None
            }
        
        stat = prompt_file.stat()
        return {
            "exists": True,
            "file_path": str(prompt_file),
            "size": stat.st_size,
            "modified_time": stat.st_mtime,
            "content_length": len(self.get_prompt(report_type))
        }


# 全局提示词服务实例
prompt_service = PromptService()
