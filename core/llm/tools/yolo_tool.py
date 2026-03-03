from typing import Any
from core.llm.memory_manager import MemoryManager
from YOLO.yolo_detector import get_detector


class YoloTool:
    """简单包装 YOLO 检测为 COZE 工具接口。"""
    name = "yolo"
    description = "通过 YOLO 分析图片并返回诊断摘要"

    def run(self, image_path: str) -> str:
        detector = get_detector()
        result = detector.detect(image_path)
        if not result.get("success"):
            return f"YOLO 检测失败: {result.get('error')}"
        return result.get("summary", "无明显病虫害")
