import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Java接口配置
JAVA_BASE_URL = "http://192.168.0.105:8080/renren-admin"
CHECKIN_API = f"{JAVA_BASE_URL}/app/facebuhuo/checkIn"

# 路径配置
DATA_DIR = BASE_DIR / "data"
TUPIAN_DIR = DATA_DIR / "tupian"
LURU_DIR = TUPIAN_DIR / "luru"
SHIBIE_DIR = TUPIAN_DIR / "shibie"
DATASET_DIR = DATA_DIR / "dataset"
MONITOR_CONFIG_PATH = DATA_DIR / "monitor_config.json"
USER_DB_PATH = DATA_DIR / "user_database.json"
CHECKIN_RECORD_PATH = DATA_DIR / "checkin_records.json"

# 人脸识别配置
FACE_THRESHOLD = 0.6  # 匹配阈值
CLEAN_INTERVAL = 600  # 图片清理间隔（秒）
HTTP_TIMEOUT = 15      # Java接口超时时间
HTTP_MAX_RETRIES = 3   # 接口重试次数
# ===================== 考勤时间规则（可自定义） =====================
# 上班签到时段：07:00-09:00（9:00前正常签到，9:00后算迟到）
CHECKIN_START = "07:00"
CHECKIN_END = "09:00"  # 签到截止时间（超过算迟到）
# 下班签退时段：17:00-19:00（18:00前签退算早退，18:00后正常签退）
CHECKOUT_START = "17:00"
CHECKOUT_END = "19:00"
CHECKOUT_NORMAL = "18:00"  # 正常签退起始时间
# 迟到/早退判定阈值（分钟，比如9:05算迟到5分钟）
LATE_THRESHOLD = 0  # 超过CHECKIN_END就算迟到，0表示无缓冲
EARLY_THRESHOLD = 0  # 早于CHECKOUT_NORMAL就算早退
# Flask配置
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB

# 模型路径
YOLO_MODEL_PATH = BASE_DIR / "models" / "yolov8l-face.pt"
ARCFACE_MODEL_DIR = BASE_DIR / "models" / "buffalo_l"
ARCFACE_MODEL_PATH = ARCFACE_MODEL_DIR / "w600k_r50.onnx"
FEATURE_DB_PATH = BASE_DIR / "data" / "face_features.csv"

# 确保目录存在
for dir_path in [DATA_DIR, TUPIAN_DIR, LURU_DIR, SHIBIE_DIR, DATASET_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# MySQL数据库配置
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "123456"
MYSQL_DATABASE = "face_attendance"
MYSQL_CHARSET = "utf8mb4"