import requests
from typing import List, Dict
from core.llm.llm_base import BaseLLMClient
from core.llm.config.doubao_config import DoubaoConfig


class DoubaoClient(BaseLLMClient):

    def __init__(self, config: DoubaoConfig):
        config.validate()
        self.api_key = config.api_key
        self.api_url = config.api_url
        self.model = config.model

    def chat(self, messages: List[Dict[str, str]]) -> str:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3
        }

        resp = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()

        data = resp.json()
        return data["choices"][0]["message"]["content"]
