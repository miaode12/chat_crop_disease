import uuid
from fastapi import APIRouter, UploadFile, File, Form,HTTPException
from typing import List, Optional
from pathlib import Path

router = APIRouter(prefix="/api")

BASE_DIR = Path(__file__).resolve().parent.parent
TEXT_DIR = BASE_DIR / "data" / "texts"
IMAGE_DIR = BASE_DIR / "data" / "images"

TEXT_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

@router.post("/upload")
async def upload(
    text: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[])
):
    request_id = str(uuid.uuid4())

    # 保存文本
    if text:
        text_path = TEXT_DIR / f"{request_id}.txt"
        text_path.write_text(text, encoding="utf-8")

    # 保存图片
    saved_images = []
    for img in images:
        suffix = Path(img.filename).suffix

        if suffix not in ALLOWED_IMAGE_SUFFIXES:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的图片格式：{suffix}，仅支持 {ALLOWED_IMAGE_SUFFIXES}"
            )

        img_path = IMAGE_DIR / f"{request_id}_{img.filename}"
        content = await img.read()
        img_path.write_bytes(content)
        saved_images.append(img_path.name)

    return {
        "request_id": request_id,
        "text_saved": bool(text),
        "images_saved": saved_images
    }
