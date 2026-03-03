"""
YOLO图像识别模块 - 识别农作物病虫害
"""
from pathlib import Path
from typing import List, Dict
from PIL import Image
import numpy as np

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False


class YOLODetector:
    """YOLO植物病虫害检测器"""
    
    def __init__(self, model_name: str = "E:\\crop_disease_pest\\backend\\best.pt"):
        """
        初始化YOLO检测器
        
        Args:
            model_name: YOLO模型名称 (yolov8n, yolov8s 等)
        """
        if not YOLO_AVAILABLE:
            raise RuntimeError(
                "ultralytics 未安装。请运行: pip install ultralytics"
            )
        
        try:
            self.model = YOLO(model_name)
        except Exception as e:
            raise RuntimeError(f"YOLO模型加载失败: {e}")
    
    def detect(self, image_path: str) -> Dict[str, any]:
        """
        检测图像中的植物病虫害
        
        Args:
            image_path: 图像文件路径
            
        Returns:
            {
                "success": bool,
                "detections": [
                    {
                        "class": "病虫害类别",
                        "confidence": 0.95,
                        "bbox": [x, y, w, h]
                    }
                ],
                "summary": "人类可读的检测结果摘要"
            }
        """
        try:
            # 运行检测
            results = self.model.predict(image_path, conf=0.3, verbose=False)
            
            detections = []
            if results and len(results) > 0:
                result = results[0]
                
                # 解析检测结果
                if result.boxes is not None:
                    for box in result.boxes:
                        detections.append({
                            "class": result.names[int(box.cls[0])],
                            "confidence": float(box.conf[0]),
                            "bbox": box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                        })
            
            # 生成摘要
            summary = self._generate_summary(detections, image_path)
            
            return {
                "success": True,
                "detections": detections,
                "summary": summary
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "detections": []
            }
    
    def _generate_summary(self, detections: List[Dict], image_path: str) -> str:
        """生成检测结果摘要"""
        if not detections:
            return "图像中未检测到明显的病虫害迹象。"
        
        # 统计各类别检测数
        class_counts = {}
        for det in detections:
            cls_name = det["class"]
            class_counts[cls_name] = class_counts.get(cls_name, 0) + 1
        
        # 按置信度排序
        detections_sorted = sorted(
            detections, 
            key=lambda x: x["confidence"], 
            reverse=True
        )
        
        summary = f"检测到以下病虫害: "
        details = []
        for cls_name, count in class_counts.items():
            details.append(f"{cls_name}({count}个)")
        
        summary += "、".join(details)
        
        # 添加最高置信度信息
        if detections_sorted:
            top_det = detections_sorted[0]
            summary += f"。最可能的病虫害是{top_det['class']}(置信度: {top_det['confidence']:.1%})"
        
        return summary


# 全局检测器实例
_detector = None


def get_detector() -> YOLODetector:
    """获取全局YOLO检测器实例"""
    global _detector
    if _detector is None:
        _detector = YOLODetector()
    return _detector
