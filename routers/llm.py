from fastapi import HTTPException, APIRouter
from core.llm.llmregister import LLM_REGISTRY
from schemas.llm import LLMConfig, LLMResponse
from core.llm.config.doubao_config import DoubaoConfig

router = APIRouter(prefix='/llm', tags=['llm'])

print("🔥 llm router imported")


@router.post("/register", response_model=LLMResponse)
def llm_register(request: LLMConfig):
    try:
        config = DoubaoConfig(**request.model_dump())
        llm_id = LLM_REGISTRY.register_doubao(config)
        return {"llm_id": llm_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
