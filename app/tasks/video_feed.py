import cv2
import time
import threading
import numpy as np
import mss
from typing import Optional
from app.config.settings import FACE_THRESHOLD, JAVA_BASE_URL
from app.utils.image import draw_chinese_text
from app.utils.http import send_checkin_to_java
from app.utils.file import load_monitor_area

# 全局视频帧（线程安全）
output_frame: Optional[np.ndarray] = None
lock = threading.Lock()

# ========== 确保这个函数是顶层定义（无缩进） ==========
def process_video_feed():
    """后台线程：屏幕捕获 + 人脸识别 + 自动签到"""

    global output_frame
    with mss.mss() as sct:
        while True:
            try:
                # 加载监控区域
                monitor_area = load_monitor_area()
                # 截图
                screenshot = sct.grab(monitor_area)
                frame = np.array(screenshot)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                # 延迟导入避免循环依赖
                from app.core.system import FaceRecognitionSystem
                fr_system = FaceRecognitionSystem()
                face_boxes = fr_system.detector.detect(frame)

                current_time = time.strftime("%Y-%m-%d %H:%M:%S")
                recognized_count = 0

                # 处理每个人脸
                for box in face_boxes:
                    x1_orig, y1_orig, x2_orig, y2_orig, conf = box
                    h, w = y2_orig - y1_orig, x2_orig - x1_orig
                    x1 = max(0, x1_orig - int(0.1 * w))
                    y1 = max(0, y1_orig - int(0.1 * h))
                    x2 = min(frame.shape[1], x2_orig + int(0.1 * w))
                    y2 = min(frame.shape[0], y2_orig + int(0.1 * h))
                    face_img = frame[y1:y2, x1:x2]

                    if face_img.size == 0 or face_img.shape[0] < 50 or face_img.shape[1] < 50:
                        continue

                    # 提取特征+匹配
                    feature = fr_system.extractor.extract_feature(face_img)
                    name, similarity = fr_system.db.match_feature(feature, FACE_THRESHOLD)

                    # 绘制结果
                    if name != "陌生人":
                        recognized_count += 1
                        color = (0, 255, 0)
                        # 自动签到
                        send_checkin_to_java(name, face_img)
                        checkin_status = "✅ 已签到"
                    else:
                        color = (0, 0, 255)
                        checkin_status = "❌ 未签到"

                    # 绘制框和文字
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    frame = draw_chinese_text(frame, f"{name} ({similarity:.2f})", (x1, y1-30), color=color)
                    frame = draw_chinese_text(frame, checkin_status, (x1, y2+5), font_size=14, color=color)

                # 绘制统计信息
                stats = f"检测到{len(face_boxes)}张人脸 | 识别{recognized_count}人 | Java: {JAVA_BASE_URL}"
                frame = draw_chinese_text(frame, stats, (10, 30), color=(255, 255, 255))
                frame = draw_chinese_text(frame, current_time, (10, 60), font_size=16, color=(255, 255, 255))

                # 更新全局帧
                with lock:
                    output_frame = frame.copy()


            except Exception as e:

                # 替换原有打印，输出详细异常（含行号、类型）

                import traceback

                print(f"\n❌ 视频流处理异常【详细信息】:")

                print(f"异常类型: {type(e).__name__}")

                print(f"异常内容: {str(e)}")

                print(f"完整堆栈:\n{traceback.format_exc()}")

                time.sleep(1)

def generate_mjpeg():
    """生成MJPEG视频流"""
    global output_frame
    while True:
        with lock:
            if output_frame is None:
                time.sleep(0.05)
                continue
            _, encoded = cv2.imencode(".jpg", output_frame)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               bytearray(encoded) + b'\r\n')