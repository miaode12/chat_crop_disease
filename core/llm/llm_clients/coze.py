from typing import List, Dict
from core.llm.llm_base import BaseLLMClient
from core.llm.config.coze_config import CozeConfig
from core.llm.memory_manager import MemoryManager
from cozepy import COZE_CN_BASE_URL
from cozepy import Coze, TokenAuth, Message, ChatEventType

class CozeAgentClient(BaseLLMClient):
    def __init__(self, config: CozeConfig):
        config.vaildate()
        self.bot_id = config.bot_id
        self.user_id = config.user_id
        self.coze = Coze(
            auth=TokenAuth(token=config.coze_api_token),
            base_url=COZE_CN_BASE_URL
        )

    def chat(self, messages: List[Dict[str, str]], session_id: str = None) -> str:
        for m in reversed(messages):
            if m.get("role")=="user":
                user_question = m.get("content","")
                break

            if not user_question:
                raise ValueError("messages中么有user消息")
            
            answer = ""
            for event in self.coze.chat.stream(
                bot_id=self.bot_id,
                user_id=self.user_id,
                additional_messages=[
                    Message.build_user_question_text(user_question)
                ],
            ):
              if event.event == ChatEventType.CONVERSATION_AUDIO_DELTA:
                  if event.message and event.message.content:
                      answer += event.message.content

        return answer  