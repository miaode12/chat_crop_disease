from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class CozeConfig(BaseModel):
    """用于配置 COZE 智能体的参数。"""
    # 具体参数根据 coze 库的实现选择，这里做通用示例
    agent_objective: str = Field(..., description="智能体目标，例如'回答农作物问题'。")
    tools: Optional[List[str]] = Field(None, description="可用工具列表，例如['yolo','web_search']。")
    temperature: float = Field(0.7, description="响应生成温度")
    max_tokens: Optional[int] = Field(None, description="最大 token 限制")

    def to_kwargs(self) -> Dict:
        # 将配置转换为 Coze 构造参数
        data = self.dict()
        # remove None values so Coze constructor can accept defaults
        return {k: v for k, v in data.items() if v is not None}
