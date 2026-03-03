"""
问答API路由 - 处理各种输入类型的问答请求
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import List, Optional
from pathlib import Path
from schemas.llm import (
    TextOnlyRequest,
    ImageOnlyRequest,
    TextAndImagesRequest,
    QuestionResponse
)
from core.llm.processing_pipeline import ProcessingPipeline


router = APIRouter(prefix='/qa', tags=['qa'])

BASE_DIR = Path(__file__).resolve().parent.parent
TEXT_DIR = BASE_DIR / "data" / "texts"
IMAGE_DIR = BASE_DIR / "data" / "images"


@router.post("/text", response_model=QuestionResponse)
async def qa_text_only(request: TextOnlyRequest):
    """
    纯文本问答
    流程: 文本 → 提示词优化 → LLM
    """
    try:
        pipeline = ProcessingPipeline(request.llm_id)
        result = pipeline.process_text_only(request.text)
        
        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "处理失败")
            )
        
        return QuestionResponse(
            input_type=result["input_type"],
            optimized_prompt=result["optimized_prompt"],
            response=result["response"],
            success=True
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"处理失败: {str(e)}"
        )


@router.post("/image", response_model=QuestionResponse)
async def qa_image_only(request: ImageOnlyRequest):
    """
    纯图像问答
    流程: 图像 → YOLO识别 → 提示词优化 → LLM
    """
    try:
        # 查找上传时保存的图像
        image_dir = IMAGE_DIR
        image_files = list(image_dir.glob(f"{request.request_id}_*"))
        
        if not image_files:
            raise HTTPException(
                status_code=404,
                detail=f"未找到请求ID为 {request.request_id} 的图像"
            )
        
        pipeline = ProcessingPipeline(request.llm_id)
        result = pipeline.process_image_only(str(image_files[0]))
        
        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "处理失败")
            )
        
        return QuestionResponse(
            request_id=request.request_id,
            input_type=result["input_type"],
            yolo_results=[result["yolo_result"]],
            optimized_prompt=result["optimized_prompt"],
            response=result["response"],
            success=True
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"处理失败: {str(e)}"
        )


@router.post("/text-and-images", response_model=QuestionResponse)
async def qa_text_and_images(request: TextAndImagesRequest):
    """
    文本+图像问答
    流程: (文本+图像) → YOLO识别 → 合并 → 提示词优化 → LLM
    """
    try:
        # 查找上传时保存的图像
        image_dir = IMAGE_DIR
        image_files = list(image_dir.glob(f"{request.request_id}_*"))
        
        if not image_files:
            raise HTTPException(
                status_code=404,
                detail=f"未找到请求ID为 {request.request_id} 的图像"
            )
        
        pipeline = ProcessingPipeline(request.llm_id)
        result = pipeline.process_text_and_images(
            request.text,
            [str(img) for img in image_files]
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "处理失败")
            )
        
        return QuestionResponse(
            request_id=request.request_id,
            input_type=result["input_type"],
            yolo_results=result["yolo_results"],
            optimized_prompt=result["optimized_prompt"],
            response=result["response"],
            success=True
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"处理失败: {str(e)}"
        )
