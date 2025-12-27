import cv2
import numpy as np
import base64
import io
from PIL import Image, ImageDraw, ImageFont
from typing import Tuple
from app.config.settings import BASE_DIR

def cv2_to_base64(cv_img: np.ndarray) -> str:
    """OpenCV图像转Base64（用于前端展示）"""
    try:
        rgb_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_img)
        buffer = io.BytesIO()
        pil_img.save(buffer, format="JPEG")
        return f"data:image/jpeg;base64,{base64.b64encode(buffer.getvalue()).decode('utf-8')}"
    except Exception as e:
        print(f"图片转Base64失败: {e}")
        # 生成错误提示图
        err_img = np.zeros((200, 400, 3), dtype=np.uint8)
        cv2.putText(
            err_img, "图片处理失败", (50, 100),
            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2
        )
        return cv2_to_base64(err_img)

def draw_chinese_text(
    cv_img: np.ndarray, text: str, pos: Tuple[int, int],
    font_size: int = 20, color: Tuple[int, int, int] = (0, 255, 0)
) -> np.ndarray:
    """在OpenCV图像上绘制中文（解决乱码）"""
    try:
        rgb_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_img)
        # 加载中文字体
        font_path = BASE_DIR / "simhei.ttf"
        font = ImageFont.truetype(str(font_path), font_size) if font_path.exists() else ImageFont.load_default()
        draw = ImageDraw.Draw(pil_img)
        draw.text(pos, text, font=font, fill=(color[2], color[1], color[0]))  # BGR→RGB
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    except Exception as e:
        print(f"绘制中文失败: {e}")
        return cv_img