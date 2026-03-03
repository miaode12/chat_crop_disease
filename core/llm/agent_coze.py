from typing import List, Dict
from core.llm.llm_base import BaseLLMClient
from core.llm.config.coze_config import CozeConfig
from core.llm.memory_manager import MemoryManager

# COZE 包在运行时按需导入，避免类型检查错误
Coze = None


class CozeAgentClient(BaseLLMClient):
    def __init__(self, config: CozeConfig):
        # 延迟导入，以便在环境中没有 coze 时也能导入模块
        global Coze
        if Coze is None:
            try:
                from coze import Coze as _Coze  # type: ignore
                Coze = _Coze
            except ImportError:
                raise RuntimeError("coze package not installed")
        self.config = config
        # Coze 本身可以内部维护记忆，但为了统一接口也使用 MemoryManager
        # 如果指定了工具列表，则转换为实际的工具对象
        kwargs = config.to_kwargs()
        if config.tools:
            tool_objs = []
            for t in config.tools:
                if t == "yolo":
                    from core.llm.tools.yolo_tool import YoloTool
                    tool_objs.append(YoloTool())
                # 可以在这里扩展更多工具
            kwargs["tools"] = tool_objs
        self.agent = Coze(**kwargs)
        self.memory = MemoryManager()

    def chat(self, messages: List[Dict[str, str]], session_id: str = None) -> str:
        """与智能体交互。

        如果提供了 session_id，则会在调用前将历史消息拼接到 prompt 中；
        调用结束后会把最新的用户消息和回答写入内存并落盘，方便会话记忆和长记忆。
        """
        # 拼装历史
        history = []
        if session_id:
            history = self.memory.get(session_id)
        # 把历史和本次输入都用统一字符串传给 Coze
        prompt_parts = []
        for msg in history:
            prompt_parts.append(f"{msg['role']}: {msg['content']}")
        for msg in messages:
            prompt_parts.append(f"{msg['role']}: {msg['content']}")
        full_prompt = "\n".join(prompt_parts)

        result = self.agent.run(full_prompt)
        answer = result.output_text if hasattr(result, 'output_text') else str(result)

        # 保存历史
        if session_id:
            # 保存用户输入和智能体回答
            for msg in messages:
                self.memory.append(session_id, msg['role'], msg['content'])
            self.memory.append(session_id, 'assistant', answer)
            self.memory.save(session_id)
        return answer
