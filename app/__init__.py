from flask import Flask
from flask_cors import CORS
from app.config.settings import MAX_CONTENT_LENGTH

# 初始化Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH  # 上传限制

# 延迟导入接口（避免循环依赖）
from app.api import face, monitor, checkin