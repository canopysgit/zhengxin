"""
征信报告处理工具 - API路由模块
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import JSONResponse
from typing import List, Optional
import logging
from datetime import datetime

from app.config.settings import get_settings, Settings
from app.services.pdf_service import pdf_processor
from app.services.ai_service import ai_service
from app.services.feishu_service import feishu_service
from app.models.schemas import (
    SystemInfoResponse, FileValidationResult, PDFExtractionResult,
    BatchProcessingResult, ReportType
)

logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()


@router.get("/info", summary="获取系统信息")
async def get_system_info(settings: Settings = Depends(get_settings)):
    """获取系统配置和限制信息"""
    try:
        return {
            "system": {
                "name": "征信报告处理工具",
                "version": "1.0.0",
                "environment": "development" if settings.DEBUG else "production"
            },
            "upload_limits": settings.get_upload_limits_info(),
            "ai_providers": settings.get_ai_providers(),
            "supported_report_types": [
                {
                    "type": "personal",
                    "name": "个人征信报告",
                    "description": "处理个人信用报告PDF文件"
                },
                {
                    "type": "corporate",
                    "name": "企业征信报告",
                    "description": "处理企业信用报告PDF文件"
                }
            ]
        }
    except Exception as e:
        logger.error(f"获取系统信息失败: {e}")
        raise HTTPException(status_code=500, detail="获取系统信息失败")


@router.post("/validate-files", summary="验证上传文件")
async def validate_files(
    files: List[UploadFile] = File(...),
    report_type: str = Form(...),
    settings: Settings = Depends(get_settings)
):
    """验证上传的文件是否符合要求"""
    try:
        # 验证报告类型
        if report_type not in ["personal", "corporate"]:
            raise HTTPException(
                status_code=400,
                detail="无效的报告类型，支持的类型: personal, corporate"
            )

        # 验证文件数量
        if len(files) > settings.MAX_FILES_PER_BATCH:
            raise HTTPException(
                status_code=400,
                detail=f"文件数量超过限制，最多允许{settings.MAX_FILES_PER_BATCH}个文件"
            )

        # 使用PDF处理器验证每个文件
        total_size = 0
        file_info = []

        for file in files:
            # 使用PDF处理器进行详细验证
            validation_result = await pdf_processor.validate_pdf_file(file)
            file_info.append(validation_result)
            total_size += validation_result["size_bytes"]

        # 验证批次总大小
        is_valid, message = settings.validate_batch_size(total_size, len(files))
        if not is_valid:
            raise HTTPException(status_code=400, detail=message)

        return {
            "status": "valid",
            "message": "所有文件验证通过",
            "report_type": report_type,
            "file_count": len(files),
            "total_size_mb": round(total_size / 1024 / 1024, 2),
            "files": file_info,
            "estimated_processing_time": f"{len(files) * 30}-{len(files) * 60}秒"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文件验证失败: {e}")
        raise HTTPException(status_code=500, detail="文件验证过程中发生错误")


@router.post("/extract-text", summary="提取PDF文本内容")
async def extract_pdf_text(
    files: Optional[List[UploadFile]] = File(None),
    report_type: Optional[str] = Form(None),
    settings: Settings = Depends(get_settings)
):
    """提取PDF文件的文本内容（用于测试和调试）"""
    try:
        # 如果没有文件，返回测试信息
        if not files:
            return {
                "status": "success",
                "message": "PDF文本提取服务正常运行",
                "service_info": {
                    "supported_formats": [".pdf"],
                    "max_file_size": f"{settings.MAX_FILE_SIZE / 1024 / 1024:.1f}MB",
                    "max_files_per_batch": settings.MAX_FILES_PER_BATCH
                },
                "timestamp": datetime.now().isoformat()
            }

        # 验证报告类型
        if report_type and report_type not in ["personal", "corporate"]:
            raise HTTPException(
                status_code=400,
                detail="无效的报告类型，支持的类型: personal, corporate"
            )

        # 使用PDF处理器批量提取文本
        result = await pdf_processor.batch_process_files(files)

        return {
            "status": "completed",
            "message": "PDF文本提取完成",
            "report_type": report_type or "未指定",
            "extraction_results": result
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF文本提取失败: {e}")
        raise HTTPException(status_code=500, detail="PDF文本提取过程中发生错误")


@router.get("/test-pdf", summary="测试PDF处理服务")
async def test_pdf_service():
    """测试PDF处理服务状态"""
    try:
        return {
            "status": "success",
            "message": "PDF处理服务正常运行",
            "service_info": {
                "supported_formats": [".pdf"],
                "engines": ["PyPDF2", "pdfplumber"],
                "features": ["文本提取", "质量评估", "批量处理"]
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"PDF服务测试失败: {e}")
        return {
            "status": "error",
            "message": f"PDF服务测试失败: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }


@router.post("/process-reports", summary="处理征信报告")
async def process_reports(
    files: List[UploadFile] = File(...),
    report_type: str = Form(...),
    company_name: Optional[str] = Form(None),
    settings: Settings = Depends(get_settings)
):
    """处理上传的征信报告文件"""
    try:
        # 首先验证文件
        validation_result = await validate_files(files, report_type, settings)

        # 验证报告类型
        if report_type not in ["personal", "corporate"]:
            raise HTTPException(
                status_code=400,
                detail="无效的报告类型，支持的类型: personal, corporate"
            )

        report_type_enum = ReportType.PERSONAL if report_type == "personal" else ReportType.CORPORATE
        batch_id = f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        logger.info(f"开始处理批次 {batch_id}，文件数量: {len(files)}，报告类型: {report_type}")

        # 实际处理逻辑
        processing_results = []

        for i, file in enumerate(files):
            file_result = {
                "filename": file.filename,
                "status": "processing",
                "message": "正在处理",
                "progress": 0,
                "start_time": datetime.now().isoformat()
            }

            try:
                # 步骤1: PDF文本提取
                file_result["message"] = "正在提取PDF文本"
                file_result["progress"] = 20

                pdf_result = await pdf_processor.extract_text_content(file)

                if pdf_result["status"] != "success":
                    file_result["status"] = "error"
                    file_result["message"] = f"PDF处理失败: {pdf_result['message']}"
                    file_result["progress"] = 0
                    processing_results.append(file_result)
                    continue

                # 步骤2: AI数据提取
                file_result["message"] = "正在调用AI服务提取数据"
                file_result["progress"] = 50

                try:
                    extracted_data = await ai_service.extract_credit_data(
                        pdf_text=pdf_result["extracted_text"],
                        report_type=report_type_enum,
                        company_name=company_name
                    )

                    # 步骤3: 发送到飞书多维表格
                    file_result["message"] = "正在发送到飞书多维表格"
                    file_result["progress"] = 80

                    try:
                        feishu_result = await feishu_service.create_record(extracted_data)
                        file_result["feishu_result"] = feishu_result
                        logger.info(f"飞书记录创建成功: {feishu_result}")
                    except Exception as feishu_error:
                        logger.error(f"飞书记录创建失败 {file.filename}: {feishu_error}")
                        file_result["feishu_error"] = str(feishu_error)
                        # 飞书失败不影响整体处理状态，继续标记为完成

                    file_result["status"] = "completed"
                    file_result["message"] = "处理完成"
                    file_result["progress"] = 100
                    file_result["extracted_data"] = extracted_data
                    file_result["pdf_info"] = {
                        "page_count": pdf_result["page_count"],
                        "text_length": pdf_result["text_length"],
                        "quality_score": pdf_result["extraction_quality"].get("score", 0)
                    }

                except Exception as ai_error:
                    logger.error(f"AI处理失败 {file.filename}: {ai_error}")
                    file_result["status"] = "partial"
                    file_result["message"] = f"PDF提取成功，AI处理失败: {str(ai_error)}"
                    file_result["progress"] = 60
                    file_result["pdf_text"] = pdf_result["extracted_text"][:1000] + "..." if len(pdf_result["extracted_text"]) > 1000 else pdf_result["extracted_text"]
                    file_result["pdf_info"] = {
                        "page_count": pdf_result["page_count"],
                        "text_length": pdf_result["text_length"],
                        "quality_score": pdf_result["extraction_quality"].get("score", 0)
                    }

            except Exception as e:
                logger.error(f"文件处理失败 {file.filename}: {e}")
                file_result["status"] = "error"
                file_result["message"] = f"处理失败: {str(e)}"
                file_result["progress"] = 0

            file_result["end_time"] = datetime.now().isoformat()
            processing_results.append(file_result)

        # 计算整体状态
        completed_count = sum(1 for r in processing_results if r["status"] == "completed")
        partial_count = sum(1 for r in processing_results if r["status"] == "partial")
        error_count = sum(1 for r in processing_results if r["status"] == "error")

        overall_status = "completed" if completed_count == len(files) else \
                        "partial" if (completed_count + partial_count) > 0 else "failed"

        return {
            "status": overall_status,
            "message": f"批次处理完成: {completed_count}个成功, {partial_count}个部分成功, {error_count}个失败",
            "batch_id": batch_id,
            "report_type": report_type,
            "company_name": company_name,
            "file_count": len(files),
            "completed_count": completed_count,
            "partial_count": partial_count,
            "error_count": error_count,
            "results": processing_results,
            "processing_time": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"处理征信报告失败: {e}")
        raise HTTPException(status_code=500, detail=f"处理征信报告时发生错误: {str(e)}")


@router.get("/status/{batch_id}", summary="查询处理状态")
async def get_processing_status(batch_id: str):
    """查询批次处理状态"""
    try:
        # TODO: 实现实际的状态查询逻辑
        # 从数据库或缓存中获取处理状态

        # 临时返回模拟状态
        return {
            "batch_id": batch_id,
            "status": "processing",
            "progress": 45,
            "completed_files": 2,
            "total_files": 5,
            "estimated_remaining": "120秒",
            "results": [
                {
                    "filename": "report1.pdf",
                    "status": "completed",
                    "progress": 100,
                    "message": "处理完成"
                },
                {
                    "filename": "report2.pdf",
                    "status": "processing",
                    "progress": 75,
                    "message": "正在调用AI服务"
                }
            ]
        }

    except Exception as e:
        logger.error(f"查询处理状态失败: {e}")
        raise HTTPException(status_code=500, detail="查询处理状态时发生错误")


@router.get("/test-ai", summary="测试AI服务")
async def test_ai_service():
    """测试AI服务连接和功能"""
    try:
        result = await ai_service.test_connection()
        return result
    except Exception as e:
        logger.error(f"AI服务测试失败: {e}")
        return {
            "status": "error",
            "message": f"AI服务测试失败: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }


@router.post("/test-extract", summary="测试征信数据提取")
async def test_extract_credit_data(
    text: str = Form(...),
    report_type: str = Form(...),
    company_name: Optional[str] = Form(None)
):
    """测试征信数据提取功能"""
    try:
        # 验证报告类型
        if report_type not in ["personal", "corporate"]:
            raise HTTPException(status_code=400, detail="无效的报告类型")

        report_type_enum = ReportType.PERSONAL if report_type == "personal" else ReportType.CORPORATE

        # 调用AI服务提取数据
        result = await ai_service.extract_credit_data(
            pdf_text=text,
            report_type=report_type_enum,
            company_name=company_name
        )

        return {
            "status": "success",
            "message": "数据提取成功",
            "data": result,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"征信数据提取测试失败: {e}")
        return {
            "status": "error",
            "message": f"数据提取失败: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }


@router.get("/test/feishu", summary="测试飞书API连接")
async def test_feishu_connection():
    """测试飞书API连接状态"""
    try:
        result = await feishu_service.test_connection()
        return result
    except Exception as e:
        logger.error(f"飞书连接测试失败: {e}")
        return {
            "status": "error",
            "message": f"飞书连接测试失败: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }


@router.get("/prompts/{prompt_type}", summary="获取提示词内容")
async def get_prompt_content(prompt_type: str):
    """获取指定类型的提示词内容"""
    try:
        if prompt_type not in ["personal", "enterprise"]:
            raise HTTPException(status_code=400, detail="无效的提示词类型")

        from app.services.prompt_service import prompt_service

        # 获取提示词内容
        content = prompt_service.get_prompt(prompt_type)

        return {
            "status": "success",
            "type": prompt_type,
            "content": content,
            "version": "v1.0",
            "last_updated": datetime.now().isoformat(),
            "length": len(content)
        }
    except Exception as e:
        logger.error(f"获取提示词失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取提示词失败: {str(e)}")


@router.put("/prompts/{prompt_type}", summary="更新提示词内容")
async def update_prompt_content(prompt_type: str, request: dict):
    """更新指定类型的提示词内容"""
    try:
        if prompt_type not in ["personal", "enterprise"]:
            raise HTTPException(status_code=400, detail="无效的提示词类型")

        content = request.get("content", "").strip()
        if not content:
            raise HTTPException(status_code=400, detail="提示词内容不能为空")

        from app.services.prompt_service import prompt_service

        # 更新提示词文件
        if prompt_type == "personal":
            prompt_service.update_personal_prompt(content)
        else:
            prompt_service.update_enterprise_prompt(content)

        return {
            "status": "success",
            "message": "提示词更新成功",
            "type": prompt_type,
            "version": "v1.1",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"更新提示词失败: {e}")
        raise HTTPException(status_code=500, detail=f"更新提示词失败: {str(e)}")


@router.post("/prompts/reload", summary="重载提示词")
async def reload_prompts():
    """重新加载所有提示词"""
    try:
        from app.services.prompt_service import prompt_service

        # 重载提示词
        prompt_service.reload_prompts()

        return {
            "status": "success",
            "message": "提示词重载成功",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"重载提示词失败: {e}")
        raise HTTPException(status_code=500, detail=f"重载提示词失败: {str(e)}")


@router.get("/test/prompt/{prompt_type}", summary="测试提示词")
async def test_prompt(prompt_type: str):
    """测试指定类型的提示词"""
    try:
        if prompt_type not in ["personal", "enterprise"]:
            raise HTTPException(status_code=400, detail="无效的提示词类型")

        from app.services.prompt_service import prompt_service

        # 获取提示词内容
        content = prompt_service.get_prompt(prompt_type)

        return {
            "status": "success",
            "message": "提示词测试成功",
            "type": prompt_type,
            "version": "v1.0",
            "length": len(content),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"测试提示词失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试提示词失败: {str(e)}")
