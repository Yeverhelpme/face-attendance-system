import cv2
import numpy as np
import warnings
from ultralytics import YOLO
from typing import List, Tuple
from app.config.settings import YOLO_MODEL_PATH

warnings.filterwarnings("ignore")

class YoloDetector:
    def __init__(self):
        if not YOLO_MODEL_PATH.exists():
            raise FileNotFoundError(f"YOLO模型不存在: {YOLO_MODEL_PATH}")
        self.model = YOLO(str(YOLO_MODEL_PATH))
        self.conf_threshold = 0.6

    def detect(self, img: np.ndarray) -> List[Tuple[int, int, int, int, float]]:
        """检测人脸，返回(x1,y1,x2,y2,置信度)"""
        results = self.model(img, conf=self.conf_threshold)
        faces = []
        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                # 边界检查
                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(img.shape[1], x2)
                y2 = min(img.shape[0], y2)
                faces.append((x1, y1, x2, y2, float(box.conf[0])))
        return faces