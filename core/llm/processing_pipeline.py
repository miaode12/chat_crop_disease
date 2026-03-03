"""
处理管道 - 整合YOLO、提示词优化和LLM调用的完整流程
"""
from typing import Optional, Dict, List
from pathlib import Path
from YOLO.yolo_detector import get_detector
from core.llm.prompt_optimizer import get_optimizer
from core.llm.llmregister import LLM_REGISTRY


class ProcessingPipeline:
    """农作物病虫害问答处理管道"""
    
    def __init__(self, llm_id: str):
        """
        初始化处理管道
        
        Args:
            llm_id: 已注册的LLM实例ID
        """
        self.llm_id = llm_id
        self.detector = get_detector()
        self.optimizer = get_optimizer()
        self.llm_client = LLM_REGISTRY.get(llm_id)
    
    def process_text_only(self, user_text: str) -> Dict:
        """
        处理纯文本输入流程
        纯文本 → 提示词优化 → ChatApp
        
        Args:
            user_text: 用户输入的文本
            
        Returns:
            {
                "input_type": "text_only",
                "optimized_prompt": "...",
                "response": "...",
                "success": bool
            }
        """
        try:
            # 步骤1: 优化提示词
            optimized_prompt = self.optimizer.optimize_text_only(user_text)
            
            # 步骤2: 构建messages
            messages = self.optimizer.build_messages(optimized_prompt)
            
            # 步骤3: 调用LLM
            response = self.llm_client.chat(messages)
            
            
            return {
                "input_type": "text_only",
                "optimized_prompt": optimized_prompt,
                "response": response,
                "success": True
            }
        
        except Exception as e:
            return {
                "input_type": "text_only",
                "error": str(e),
                "success": False
            }
    
    def process_image_only(self, image_path: str) -> Dict:
        """
        处理纯图像输入流程
        图像 → YOLO识别 → 提示词优化 → ChatApp
        
        Args:
            image_path: 图像文件路径
            
        Returns:
            {
                "input_type": "image_only",
                "yolo_result": {...},
                "optimized_prompt": "...",
                "response": "...",
                "success": bool
            }
        """
        try:
            # 步骤1: YOLO检测
            yolo_result = self.detector.detect(image_path)
            
            if not yolo_result["success"]:
                return {
                    "input_type": "image_only",
                    "error": yolo_result.get("error", "YOLO检测失败"),
                    "success": False
                }
            
            # 步骤2: 优化提示词
            yolo_summary = yolo_result["summary"]
            optimized_prompt = self.optimizer.optimize_image_only(yolo_summary)
            
            # 步骤3: 构建messages
            messages = self.optimizer.build_messages(optimized_prompt)
            
            # 步骤4: 调用LLM
            response = self.llm_client.chat(messages)
            
            return {
                "input_type": "image_only",
                "yolo_result": yolo_result,
                "optimized_prompt": optimized_prompt,
                "response": response,
                "success": True
            }
        
        except Exception as e:
            return {
                "input_type": "image_only",
                "error": str(e),
                "success": False
            }
    
    def process_text_and_images(
        self, 
        user_text: str, 
        image_paths: List[str]
    ) -> Dict:
        """
        处理文本+图像输入流程
        (图像+文字) → YOLO识别 → 合并文字 → 提示词优化 → ChatApp
        
        Args:
            user_text: 用户输入的文本
            image_paths: 图像文件路径列表
            
        Returns:
            {
                "input_type": "text_and_images",
                "yolo_results": [...],
                "optimized_prompt": "...",
                "response": "...",
                "success": bool
            }
        """
        try:
            # 步骤1: YOLO检测所有图像
            yolo_results = []
            yolo_summaries = []
            
            for image_path in image_paths:
                yolo_result = self.detector.detect(image_path)
                yolo_results.append(yolo_result)
                
                if yolo_result["success"]:
                    yolo_summaries.append(yolo_result["summary"])
            
            # 步骤2: 合并YOLO结果
            combined_yolo_summary = "图像分析结果：\n" + "\n".join(yolo_summaries) if yolo_summaries else "未检测到明显病虫害"
            
            # 步骤3: 优化提示词（合并文字和YOLO结果）
            optimized_prompt = self.optimizer.optimize_text_with_image(
                user_text, 
                combined_yolo_summary
            )
            
            # 步骤4: 构建messages
            messages = self.optimizer.build_messages(optimized_prompt)
            
            # 步骤5: 调用LLM
            response = self.llm_client.chat(messages)
            
            return {
                "input_type": "text_and_images",
                "yolo_results": yolo_results,
                "optimized_prompt": optimized_prompt,
                "response": response,
                "success": True
            }
        
        except Exception as e:
            return {
                "input_type": "text_and_images",
                "error": str(e),
                "success": False
            }
