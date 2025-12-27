import threading
from app.config.settings import SHIBIE_DIR, CLEAN_INTERVAL
from app.utils.file import clean_folder

def start_clean_task():
    """启动图片清理任务（循环执行）"""
    def clean_loop():
        while True:
            clean_folder(str(SHIBIE_DIR))
            threading.Timer(CLEAN_INTERVAL, clean_loop).start()
            break  # 避免重复创建定时器
    clean_loop()