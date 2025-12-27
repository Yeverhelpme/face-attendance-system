import csv
import numpy as np
from typing import List
from app.config.settings import FEATURE_DB_PATH

class FeatureDB:
    def __init__(self):
        self.features: List[np.ndarray] = []
        self.names: List[str] = []
        self._load_db()

    def _load_db(self):
        """加载特征库（容错处理）"""
        if not FEATURE_DB_PATH.exists():
            return
        try:
            with open(FEATURE_DB_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                for row_num, row in enumerate(reader, 1):
                    if len(row) != 2:
                        print(f"⚠️ 特征库第{row_num}行格式错误，跳过")
                        continue
                    name, feat_str = row
                    try:
                        feature = np.array(eval(feat_str), dtype=np.float32)
                        if feature.shape == (512,):
                            self.names.append(name)
                            self.features.append(feature)
                        else:
                            print(f"⚠️ 特征库第{row_num}行维度错误，跳过")
                    except Exception as e:
                        print(f"⚠️ 特征库第{row_num}行解析失败: {e}")
        except Exception as e:
            print(f"❌ 特征库加载失败: {e}")

    def save_feature(self, name: str, feature: np.ndarray):
        """保存特征到CSV"""
        if feature.shape != (512,):
            raise ValueError("特征维度必须为512")
        with open(FEATURE_DB_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([name, feature.tolist()])
        self.names.append(name)
        self.features.append(feature)

    def match_feature(self, feature: np.ndarray, threshold: float = 0.6) -> tuple:
        """匹配特征，返回(姓名, 相似度)"""
        if not self.features:
            return "陌生人", 0.0
        similarities = [np.dot(feature, feat) for feat in self.features]
        max_sim = max(similarities)
        max_idx = similarities.index(max_sim)
        return (self.names[max_idx], float(max_sim)) if max_sim >= threshold else ("陌生人", float(max_sim))