import os
import json
import mss
from app.config.settings import MONITOR_CONFIG_PATH
def load_monitor_area():
    """加载监控区域（删文件后默认全屏，防错版）"""
    with mss.mss() as sct:
        default_area = sct.monitors[1]
    return default_area
def save_monitor_area(area):
    """保存监控区域到配置文件（保留，防止导入报错）"""
    with open(MONITOR_CONFIG_PATH, "w") as f:
        json.dump(area, f)
def clean_folder(folder_path: str, extensions: tuple = ('.jpg', '.jpeg', '.png')):
    """清理指定目录下的图片文件"""
    if not os.path.exists(folder_path):
        print(f"📂 {folder_path} 不存在，无需清理")
        return
    deleted = 0
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(extensions):
            file_path = os.path.join(folder_path, filename)
            try:
                os.remove(file_path)
                deleted += 1
            except Exception as e:
                print(f"❌ 删除{file_path}失败: {e}")
    print(f"🧹 清理完成，共删除{deleted}张图片")