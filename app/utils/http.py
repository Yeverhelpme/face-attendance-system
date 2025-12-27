import time
import requests
import cv2
import numpy as np
from app.config.settings import CHECKIN_API, HTTP_TIMEOUT, HTTP_MAX_RETRIES

# 全局签到记录（按天重置）
checked_users = set()
last_check_date = time.strftime('%Y%m%d')


def send_checkin_to_java(name: str, face_img: np.ndarray) -> bool:
    """调用Java签到接口（带重试+去重）"""
    global checked_users, last_check_date

    # 日期重置
    current_date = time.strftime('%Y%m%d')
    if current_date != last_check_date:
        checked_users.clear()
        last_check_date = current_date
        print(f"📅 新的一天({current_date})，重置签到记录")

    user_key = f"{name}_{current_date}"
    if user_key in checked_users:
        print(f"ℹ️ {name} 今日已签到，跳过")
        return True

    # 图片编码
    _, img_encoded = cv2.imencode('.jpg', face_img)
    files = {'file': (f'{name}_{int(time.time())}.jpg', img_encoded.tobytes(), 'image/jpeg')}
    data = {'username': name}

    # 重试逻辑
    for attempt in range(HTTP_MAX_RETRIES):
        try:
            print(f"🌐 第{attempt + 1}次调用Java接口: {CHECKIN_API}")
            resp = requests.post(CHECKIN_API, files=files, data=data, timeout=HTTP_TIMEOUT)

            if resp.status_code == 200:
                result = resp.json()
                if result.get('code') == 0:
                    print(f"✅ {name} 签到成功: {result.get('data')}")
                    checked_users.add(user_key)
                    return True
                else:
                    print(f"❌ {name} 签到失败: {result.get('msg')}")
            else:
                print(f"❌ HTTP错误: {resp.status_code}")
        except Exception as e:
            print(f"🌐 网络错误({attempt + 1}/{HTTP_MAX_RETRIES}): {e}")
            time.sleep(2 * (attempt + 1))  # 递增等待时间

    print(f"❌ {name} 所有重试失败")
    return False