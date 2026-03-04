from pydantic import BaseModel, Field
from cozepy import COZE_CN_BASE_URL
import os


class CozeConfig(BaseModel):
    """Coze 客户端配置"""

    coze_api_base: str = Field(
        default=COZE_CN_BASE_URL,
        description="Coze API base url"
    )

    bot_id: str = Field(
        default_factory=lambda: os.getenv("COZE_BOT_ID", "7611085873278664758"),
        description="Coze bot id"
    )

    user_id: str = Field(
        default_factory=lambda: os.getenv("COZE_USER_ID", "123456789"),
        description="User id"
    )

    api_token: str = Field(
        default_factory=lambda: os.getenv("COZE_API_TOKEN", ""),
        description="Coze API token"
    )

    def validate(self):
        if not self.api_token:
            raise ValueError("COZE_API_TOKEN is not set")

        if not self.bot_id:
            raise ValueError("COZE_BOT_ID is not set")