import cv2
import numpy as np
import onnxruntime
import warnings
from app.config.settings import ARCFACE_MODEL_PATH

warnings.filterwarnings("ignore")


class ArcFaceExtractor:
    def __init__(self):
        if not ARCFACE_MODEL_PATH.exists():
            raise FileNotFoundError(f"ArcFace模型不存在: {ARCFACE_MODEL_PATH}")

        self.session = onnxruntime.InferenceSession(
            str(ARCFACE_MODEL_PATH),
            providers=["CPUExecutionProvider"]
        )
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name

    def extract_feature(self, face_img: np.ndarray) -> np.ndarray:
        """提取人脸特征向量（512维）"""
        if face_img is None or face_img.size == 0:
            raise ValueError("输入人脸图片无效")

        # 预处理
        face_rgb = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        face_resized = cv2.resize(face_rgb, (112, 112))
        face_transposed = face_resized.transpose(2, 0, 1)
        mean = np.array([127.5] * 3, dtype=np.float32).reshape(3, 1, 1)
        std = np.array([128.0] * 3, dtype=np.float32).reshape(3, 1, 1)
        face_normalized = (face_transposed - mean) / std
        input_blob = np.expand_dims(face_normalized, axis=0).astype(np.float32)

        # 推理
        feature = self.session.run([self.output_name], {self.input_name: input_blob})[0][0]
        return feature / np.linalg.norm(feature)  # 归一化