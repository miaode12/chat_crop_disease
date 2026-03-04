from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class LLMConfig(BaseModel):
    backend: str 

    #Coze注册
    user_id:str = Field(default="123456")
    bot_id: str = Field(default="7611085873278664758")
    coze_api_token:str=Field(
        default='pat_4o7XwZj7atJjTZO2pgu2difIPUMMgFooRfKRwZ3OQvIbg5XqnQQ3jucCiVUffn79'
    ) 

    #豆包注册
    api_key: str = Field(..., description="Doubao API Key")
    api_url: str = Field(
        default="https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    )

    model: str = Field(
        default="doubao-1-5-pro-32k-250115"
    )


class LLMResponse(BaseModel):
    llm_id: str = Field(..., description="LLM 实例 ID")


class YOLODetection(BaseModel):
    """YOLO检测结果单个检测框"""
    class_name: str = Field(..., description="检测类别")
    confidence: float = Field(..., description="置信度 0-1")
    bbox: List[float] = Field(..., description="边界框 [x1, y1, x2, y2]")


class YOLOResult(BaseModel):
    """YOLO检测结果"""
    success: bool = Field(..., description="检测是否成功")
    detections: List[YOLODetection] = Field(default=[], description="检测结果列表")
    summary: Optional[str] = Field(None, description="检测摘要")
    error: Optional[str] = Field(None, description="错误信息")


class QuestionRequest(BaseModel):
    """问答请求基类"""
    llm_id: str = Field(..., description="LLM实例ID")


class TextOnlyRequest(QuestionRequest):
    """纯文本问答请求"""
    text: str = Field(..., description="用户输入的文本")


class ImageOnlyRequest(QuestionRequest):
    """纯图像问答请求"""
    request_id: str = Field(..., description="上传请求ID")


class TextAndImagesRequest(QuestionRequest):
    """文本+图像问答请求"""
    text: str = Field(..., description="用户输入的文本")
    request_id: str = Field(..., description="上传请求ID")


class QuestionResponse(BaseModel):
    """问答响应"""
    request_id: Optional[str] = Field(None, description="请求ID")
    input_type: str = Field(..., description="输入类型: text_only/image_only/text_and_images")
    yolo_results: Optional[List[YOLOResult]] = Field(None, description="YOLO检测结果")
    optimized_prompt: str = Field(..., description="优化后的提示词")
    response: str = Field(..., description="LLM的回答")
    success: bool = Field(..., description="是否处理成功")
    error: Optional[str] = Field(None, description="错误信息")