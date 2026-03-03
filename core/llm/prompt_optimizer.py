"""
提示词优化器 - 针对农作物病虫害问答场景优化用户输入
"""
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class PromptOptimizerConfig:
    """提示词优化器配置"""
    system_prompt: str = """你是一位专业的农业专家，专门研究农作物病虫害防治。
请根据用户提供的信息，给出专业、准确、实用的建议。
如果用户提供了图像分析结果，请结合图像分析结果进行回答。
请用中文回答，语言要通俗易懂，适合农民理解。"""
    
    max_prompt_length: int = 2000
    temperature: float = 0.3


class PromptOptimizer:
    """农作物病虫害问答提示词优化器"""
    
    def __init__(self, config: Optional[PromptOptimizerConfig] = None):
        """
        初始化提示词优化器
        
        Args:
            config: 优化器配置，如果为None则使用默认配置
        """
        self.config = config or PromptOptimizerConfig()
    
    def optimize_text_only(self, user_text: str) -> str:
        """
        优化纯文本输入
        
        Args:
            user_text: 用户输入的文本
            
        Returns:
            优化后的提示词
        """
        # 清理和规范化用户输入
        cleaned_text = self._clean_text(user_text)
        
        # 添加农业专家上下文
        optimized_prompt = f"""
用户问题：{cleaned_text}

请作为农业专家回答以下问题：
1. 分析问题中描述的病虫害症状
2. 提供可能的病虫害类型
3. 给出防治建议
4. 提供预防措施
5. 如果有必要，建议进一步检查的方法

请用通俗易懂的中文回答，适合农民理解。
"""
        return self._truncate_prompt(optimized_prompt)
    
    def optimize_image_only(self, yolo_summary: str) -> str:
        """
        优化纯图像输入（基于YOLO检测结果）
        
        Args:
            yolo_summary: YOLO检测结果摘要
            
        Returns:
            优化后的提示词
        """
        optimized_prompt = f"""
图像分析结果：{yolo_summary}

请作为农业专家分析以上图像检测结果：
1. 根据检测到的病虫害类型，详细描述其特征
2. 分析该病虫害对农作物的危害
3. 提供具体的防治方案
4. 建议预防措施
5. 如果有多种病虫害，分别说明

请用通俗易懂的中文回答，适合农民理解。
"""
        return self._truncate_prompt(optimized_prompt)
    
    def optimize_text_with_image(self, user_text: str, yolo_summary: str) -> str:
        """
        优化文本+图像输入
        
        Args:
            user_text: 用户输入的文本
            yolo_summary: YOLO检测结果摘要
            
        Returns:
            优化后的提示词
        """
        # 清理和规范化用户输入
        cleaned_text = self._clean_text(user_text)
        
        optimized_prompt = f"""
用户问题：{cleaned_text}

图像分析结果：{yolo_summary}

请作为农业专家，结合用户问题和图像分析结果：
1. 综合分析用户描述和图像检测结果
2. 确认病虫害类型和严重程度
3. 提供针对性的防治建议
4. 给出具体的操作步骤
5. 建议预防措施和注意事项

请用通俗易懂的中文回答，适合农民理解。
"""
        return self._truncate_prompt(optimized_prompt)
    
    def build_messages(self, optimized_prompt: str) -> List[Dict[str, str]]:
        """
        构建LLM消息
        
        Args:
            optimized_prompt: 优化后的提示词
            
        Returns:
            OpenAI风格的消息列表
        """
        return [
            {"role": "system", "content": self.config.system_prompt},
            {"role": "user", "content": optimized_prompt}
        ]
    
    def _clean_text(self, text: str) -> str:
        """
        清理和规范化文本
        
        Args:
            text: 原始文本
            
        Returns:
            清理后的文本
        """
        # 去除首尾空白
        cleaned = text.strip()
        
        # 合并多个空白字符
        import re
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # 确保以句号结束（如果不是问句）
        if not cleaned.endswith(('?', '？', '!', '！', '.', '。')):
            cleaned += '。'
        
        return cleaned
    
    def _truncate_prompt(self, prompt: str) -> str:
        """
        截断提示词，确保不超过最大长度
        
        Args:
            prompt: 原始提示词
            
        Returns:
            截断后的提示词
        """
        if len(prompt) <= self.config.max_prompt_length:
            return prompt
        
        # 截断到最大长度，保留完整句子
        truncated = prompt[:self.config.max_prompt_length]
        
        # 找到最后一个句号、问号或感叹号
        last_sentence_end = max(
            truncated.rfind('。'),
            truncated.rfind('？'),
            truncated.rfind('！'),
            truncated.rfind('.'),
            truncated.rfind('?'),
            truncated.rfind('!')
        )
        
        if last_sentence_end > 0:
            truncated = truncated[:last_sentence_end + 1]
        
        return truncated


# 全局优化器实例
_optimizer = None


def get_optimizer() -> PromptOptimizer:
    """获取全局提示词优化器实例"""
    global _optimizer
    if _optimizer is None:
        _optimizer = PromptOptimizer()
    return _optimizer