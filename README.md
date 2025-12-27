# 人脸识别考勤系统

![Python](https://img.shields.io/badge/Python-3.8+-brightgreen.svg)
![Flask](https://img.shields.io/badge/Flask-3.1.2-blue.svg)
![YOLOv8](https://img.shields.io/badge/YOLOv8-latest-red.svg)
![ArcFace](https://img.shields.io/badge/ArcFace-ONNX-yellow.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)

## 项目简介

本项目是一个基于Flask框架开发的智能人脸识别考勤系统，集成了YOLOv8人脸检测和ArcFace人脸特征提取技术，实现了高效、准确的人脸识别考勤功能。系统支持人脸录入、实时考勤、数据管理和查询等功能，采用MySQL数据库存储数据，提供RESTful API接口，便于与其他系统集成。

## 功能特性

### 📸 人脸录入与管理
- 支持上传人脸图片进行特征提取和存储
- 自动检测图片中的人脸，确保单人脸录入
- 用户信息管理，支持ID和姓名的绑定

### 📋 考勤管理
- 自动签到/签退功能，识别成功后自动记录
- 支持设置签到/签退时间段和迟到/早退规则
- 每日自动创建签到表，优化数据存储结构

### 📊 数据管理与查询
- MySQL数据库存储用户信息和签到记录
- 提供RESTful API接口查询个人和全员签到记录
- 支持按日期、用户ID等条件查询

### 🔧 系统管理
- 视频流处理线程，支持实时屏幕捕获和识别
- 图片资源定时清理，优化磁盘空间使用
- 详细的日志记录，便于系统维护和调试

## 技术栈

### 后端框架
- **Flask**: Web应用框架，用于构建RESTful API
- **Flask-CORS**: 处理跨域请求

### 计算机视觉
- **YOLOv8**: 人脸检测算法，高效准确
- **ArcFace**: 人脸特征提取模型，确保识别准确性
- **OpenCV**: 图像处理库
- **ONNX Runtime**: 模型推理引擎

### 数据库
- **MySQL**: 关系型数据库，用于数据存储
- **PyMySQL**: MySQL数据库驱动

### 其他依赖
- **NumPy**: 数值计算库
- **Pillow**: 图像处理库
- **Requests**: HTTP请求库
- **MSS**: 屏幕捕获库

## 环境要求

- Python 3.8+
- MySQL 8.0+
- 至少4GB RAM
- GPU加速（可选，用于提高模型推理速度）

## 安装步骤

### 1. 克隆项目

```bash
git clone https://github.com/Yeverhelpme/face-attendance-system.git
cd face-attendance-system
```

### 2. 创建虚拟环境

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置数据库

修改 `app/config/settings.py` 文件，配置MySQL数据库连接信息：

```python
# MySQL配置
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "your_password"
MYSQL_DATABASE = "face_attendance"
```

### 5. 下载模型文件

系统使用YOLOv8和ArcFace模型，需要下载以下模型文件：

1. **YOLOv8人脸检测模型**：
   - 已包含在项目中：`models/yolov8l-face.pt`

2. **ArcFace特征提取模型**：
   - 下载 `w600k_r50.onnx` 文件
   - 解压 `models/buffalo_l/` 目录下的压缩包获得
   - 或者从 [InsightFace Model Zoo](https://github.com/deepinsight/insightface/tree/master/model_zoo) 下载

### 6. 运行项目

```bash
python run.py
```

## 使用方法

### 1. 系统启动

运行 `run.py` 文件后，系统会自动完成以下初始化：
- 数据库连接和初始化
- 创建用户表和当日签到表
- 启动视频流处理线程
- 启动图片清理任务

### 2. 人脸录入

使用API接口进行人脸录入：

```bash
curl -X POST -F "id=1001" -F "name=张三" -F "image=@face.jpg" http://localhost:5000/register
```

### 3. 考勤查询

#### 查询全员签到记录

```bash
curl http://localhost:5000/checkin/all
```

#### 查询个人签到记录

```bash
curl http://localhost:5000/checkin/user?user_id=1001
```

### 4. 实时考勤

系统启动后会自动启动视频流处理线程，实时捕获屏幕画面并进行人脸识别，识别成功后自动记录考勤信息。

## API接口说明

### 1. 人脸录入接口

- **URL**: `/register`
- **方法**: `POST`
- **参数**: 
  - `id`: 用户ID（数字）
  - `name`: 用户姓名
  - `image`: 人脸图片文件
- **返回**: JSON格式的响应，包含成功状态和消息

### 2. 全员签到记录查询

- **URL**: `/checkin/all`
- **方法**: `GET`
- **返回**: JSON格式的响应，包含所有签到记录

### 3. 个人签到记录查询

- **URL**: `/checkin/user`
- **方法**: `GET`
- **参数**: 
  - `user_id`: 用户ID
- **返回**: JSON格式的响应，包含指定用户的签到记录

## 项目结构

```
face-attendance-system/
├── app/
│   ├── api/              # API路由
│   │   ├── __init__.py
│   │   ├── checkin.py    # 签到相关API
│   │   ├── face.py       # 人脸相关API
│   │   └── monitor.py    # 监控相关API
│   ├── config/           # 配置文件
│   │   ├── __init__.py
│   │   └── settings.py   # 系统配置
│   ├── core/             # 核心功能
│   │   ├── __init__.py
│   │   ├── db_connection.py  # 数据库连接
│   │   ├── detector.py   # 人脸检测
│   │   ├── extractor.py  # 特征提取
│   │   ├── feature_db.py # 特征数据库
│   │   └── system.py     # 系统核心类
│   ├── tasks/            # 定时任务
│   │   ├── __init__.py
│   │   ├── clean_task.py # 图片清理任务
│   │   └── video_feed.py # 视频流处理
│   ├── utils/            # 工具函数
│   │   ├── __init__.py
│   │   ├── file.py       # 文件操作
│   │   ├── http.py       # HTTP工具
│   │   └── image.py      # 图像处理
│   └── __init__.py       # 应用初始化
├── docs/                 # 文档
├── fonts/                # 字体文件
├── logs/                 # 日志文件
├── models/               # 模型文件
│   ├── buffalo_l/        # ArcFace模型
│   └── yolov8l-face.pt   # YOLOv8人脸检测模型
├── requirements.txt      # 依赖列表
├── run.py                # 项目入口
└── README.md             # 项目说明
```

## 贡献指南

欢迎提交Issue和Pull Request！请确保您的代码符合项目的代码风格和质量要求。

## 许可证

本项目采用MIT许可证，详情请查看LICENSE文件。

## 联系方式

如果您有任何问题或建议，请通过以下方式联系：

- GitHub: [Yeverhelpme](https://github.com/Yeverhelpme)
- Email: 2274317131@qq.com

---

**感谢使用人脸识别考勤系统！** 🎉
