from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from routers.upload import router as upload_router
from routers.llm import router as llm_router
from routers.qa import router as qa_router

app = FastAPI(title="病虫害问答",version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册所有路由
app.include_router(upload_router)
app.include_router(llm_router)
app.include_router(qa_router)

@app.get("/")
async def root():
    return {"message": "农作物病虫害问答系统 v1.0"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
