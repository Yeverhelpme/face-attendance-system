import os
import time
from flask import request, jsonify
from app import app
from app.config.settings import LURU_DIR, SHIBIE_DIR
from app.core.system import FaceRecognitionSystem
from app.utils.image import cv2_to_base64
from app.core.db_connection import DB
import cv2
# 初始化人脸识别系统（单例）
fr_system = FaceRecognitionSystem()

@app.route("/register", methods=["POST"])
def register_face():
    """人脸录入接口"""
    try:
        user_id = request.form.get("id")
        name = request.form.get("name")
        image_file = request.files.get("image")

        if not all([user_id, name, image_file]):
            return jsonify({"success": False, "msg": "缺少ID/姓名/图片"}), 400
        if not user_id.isdigit():
            return jsonify({"success": False, "msg": "ID必须为数字"}), 400
        if not image_file.filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            return jsonify({"success": False, "msg": "仅支持JPG/PNG"}), 400

        # 保存图片
        prefix = f"{name}_{user_id}_"
        count = len([f for f in os.listdir(LURU_DIR) if f.startswith(prefix)]) + 1
        img_path = LURU_DIR / f"{prefix}{count}.jpg"
        image_file.save(str(img_path))

        # 调用录入逻辑
        success, msg = fr_system.register_face(user_id, name, str(img_path))
        return jsonify({"success": success, "name": name, "msg": msg})

    except Exception as e:
        return jsonify({"success": False, "msg": f"服务器错误: {str(e)}"}), 500


@app.route("/checkin/all", methods=["GET"])
def query_all_checkins():
    """查询全部签到记录接口"""
    try:
        # 获取所有签到表
        query = "SHOW TABLES LIKE 'checkin_%'"
        tables_result = DB.execute_query(query)
        
        if not tables_result:
            return jsonify({"success": True, "records": [], "total": 0})
        
        all_records = []
        # 查询每个签到表的数据
        for table in tables_result:
            # 使用更健壮的方式获取表名，遍历字典的键
            table_name = list(table.values())[0]
            query = f"SELECT user_id, name, status, check_time, create_time FROM {table_name}"
            result = DB.execute_query(query)
            
            if result:
                for record in result:
                    # 格式化时间
                    record['check_time'] = record['check_time'].strftime("%Y-%m-%d %H:%M:%S")
                    record['create_time'] = record['create_time'].strftime("%Y-%m-%d %H:%M:%S")
                    all_records.append(record)
        
        return jsonify({"success": True, "records": all_records, "total": len(all_records)})
    
    except Exception as e:
        return jsonify({"success": False, "msg": f"服务器错误: {str(e)}"}), 500


@app.route("/checkin/user", methods=["GET"])
def query_user_checkins():
    """查询个人签到记录接口"""
    try:
        user_id = request.args.get("user_id")
        if not user_id:
            return jsonify({"success": False, "msg": "缺少用户ID"}), 400
        
        # 获取所有签到表
        query = "SHOW TABLES LIKE 'checkin_%'"
        tables_result = DB.execute_query(query)
        
        if not tables_result:
            return jsonify({"success": True, "records": [], "total": 0})
        
        user_records = []
        # 查询每个签到表中该用户的数据
        for table in tables_result:
            # 使用更健壮的方式获取表名，遍历字典的键
            table_name = list(table.values())[0]
            query = f"SELECT user_id, name, status, check_time, create_time FROM {table_name} WHERE user_id = %s"
            result = DB.execute_query(query, (user_id,))
            
            if result:
                for record in result:
                    # 格式化时间
                    record['check_time'] = record['check_time'].strftime("%Y-%m-%d %H:%M:%S")
                    record['create_time'] = record['create_time'].strftime("%Y-%m-%d %H:%M:%S")
                    user_records.append(record)
        
        return jsonify({"success": True, "records": user_records, "total": len(user_records)})
    
    except Exception as e:
        return jsonify({"success": False, "msg": f"服务器错误: {str(e)}"}), 500

@app.route("/recognize", methods=["POST"])
def recognize_face():
    """人脸识别接口"""
    try:
        image_files = request.files.getlist("image")
        if not image_files:
            return jsonify({"success": False, "msg": "缺少图片"}), 400

        all_results = []
        for image_file in image_files:
            if not image_file.filename:
                continue

            # 保存临时图片
            timestamp = int(time.time())
            suffix = os.urandom(4).hex()
            img_name = f"temp_{timestamp}_{suffix}_{image_file.filename}"
            img_path = SHIBIE_DIR / img_name
            image_file.save(str(img_path))

            # 识别
            status, results, msg = fr_system.recognize_face(str(img_path))

            # 生成Base64
            img = cv2.imread(str(img_path))
            base64_img = cv2_to_base64(img) if img is not None else None

            all_results.append({
                "original_image_base64": base64_img,
                "results": results,
                "filename": image_file.filename
            })

        return jsonify({"success": True, "images_results": all_results})

    except Exception as e:
        return jsonify({"success": False, "msg": f"服务器错误: {str(e)}"}), 500