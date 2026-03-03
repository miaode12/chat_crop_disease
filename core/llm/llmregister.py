from typing import Dict
import uuid
from core.llm.llm_base import BaseLLMClient
from core.llm.llm_clients.doubao import DoubaoClient
from core.llm.config.doubao_config import DoubaoConfig


class LLMRegister:
    def __init__(self):
        self._clients: Dict[str,DoubaoClient] = {}

    def register_doubao(self, config: DoubaoConfig)->str:
        '''

        注册一个DouBao LLM,返回llm_id

        '''
        llm_id = str(uuid.uuid4())
        self._clients[llm_id] = DoubaoClient(config)
        return llm_id

    def get(self, llm_id:str)->DoubaoClient:
        if llm_id not in self._clients:
            raise KeyError(f"LLM not registered: {llm_id}")
        return self._clients[llm_id]

    def remove(self, llm_id:str)->None:
        self._clients.pop(llm_id, None)


LLM_REGISTRY = LLMRegister()
