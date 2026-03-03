from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass
class DoubaoConfig:
    api_key: str = os.getenv("DOUBAO_API_KEY", "")
    api_url: str = os.getenv("DOUBAO_API_URL", "https://ark.cn-beijing.volces.com/api/v3/chat/completions")
    model: str = os.getenv("DOUBAO_MODEL", "doubao-1-5-pro-32k-250115")

    def validate(self):
        if not self.api_key:
            raise ValueError("DOUBAO_API_KEY is not set. Please set it in your .env file or environment variables.")
