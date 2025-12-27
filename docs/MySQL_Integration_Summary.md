# MySQL数据库集成总结

## 项目概述

本项目是一个基于YOLOv8和ArcFace的人脸识别考勤系统，现已成功集成MySQL数据库，替代了原有的JSON文件存储方式。

## 主要实现功能

### 1. 数据库连接与初始化
- **数据库连接单例**：创建了`DatabaseConnection`类，实现高效的数据库连接管理
- **自动数据库创建**：如果`face_attendance`数据库不存在，系统会自动创建
- **用户表创建**：自动创建存储用户信息的`users`表
- **每日签到表创建**：系统启动时自动创建当日签到表（格式：`checkin_YYYY_MM_DD`）

### 2. 数据存储与管理
- **用户信息存储**：用户表(`users`)记录用户ID和姓名等基本信息
- **签到记录存储**：每日签到表(`checkin_YYYY_MM_DD`)记录签到/签退时间、状态等信息
- **数据索引优化**：为签到表添加了用户ID、状态和签到时间的索引，提高查询效率

### 3. RESTful查询接口
- **全部签到记录查询**：`/checkin/all` - 返回所有日期的签到记录
- **个人签到记录查询**：`/checkin/user?user_id=xxx` - 返回指定用户的所有签到记录
- **响应格式**：JSON格式，包含成功状态、记录列表和记录总数

### 4. 错误处理与稳定性
- **数据库重连机制**：当数据库连接失败时，自动尝试重新连接
- **事务管理**：对数据库更新操作使用事务，确保数据一致性
- **详细日志**：记录数据库操作和错误信息，便于调试和维护

## 关键文件修改

### 1. `app/core/db_connection.py`
- 创建了`DatabaseConnection`单例类
- 实现了数据库连接、查询、更新等方法
- 添加了`create_checkin_table`和`create_user_table`函数
- 实现了自动创建数据库的功能

### 2. `app/config/settings.py`
- 添加了MySQL数据库配置参数（主机、端口、用户名、密码等）

### 3. `app/core/system.py`
- 更新了用户数据加载方法，从MySQL读取用户信息
- 更新了签到记录加载方法，从MySQL读取签到记录
- 更新了签到方法，将签到记录保存到MySQL数据库

### 4. `app/api/face.py`
- 添加了`/checkin/all`接口，查询所有签到记录
- 添加了`/checkin/user`接口，查询个人签到记录

### 5. `run.py`
- 添加了数据库初始化逻辑
- 系统启动时自动创建用户表和当日签到表

## 技术栈

- **Flask**：Web框架，提供API接口
- **YOLOv8**：人脸检测模型
- **ArcFace**：人脸特征提取模型
- **MySQL**：关系型数据库，用于数据存储
- **pymysql**：MySQL数据库驱动
- **OpenCV**：图像处理库

## 使用说明

### 1. 启动系统
```bash
python run.py
```

### 2. 查询接口

#### 查询所有签到记录
```bash
curl http://localhost:5000/checkin/all
```

#### 查询个人签到记录
```bash
curl http://localhost:5000/checkin/user?user_id=123
```

### 3. 预期响应格式

```json
{
  "success": true,
  "records": [
    {
      "user_id": "123",
      "name": "张三",
      "status": "签到",
      "check_time": "2025-12-27 08:30:00",
      "create_time": "2025-12-27 08:30:00"
    }
  ],
  "total": 1
}
```

## 总结

本项目成功实现了MySQL数据库的集成，替代了原有的JSON文件存储方式，提高了系统的稳定性和可扩展性。通过每日自动创建签到表的方式，实现了签到记录的高效管理和查询。新增的RESTful接口提供了灵活的数据查询功能，方便用户获取签到信息。