from abc import ABC, abstractmethod
from typing import List, Dict


class BaseLLMClient(ABC):

    @abstractmethod
    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        messages: OpenAI 风格 messages
        return: 模型原始文本输出
        """
        pass
