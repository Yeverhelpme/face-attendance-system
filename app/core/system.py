import cv2
import json
import time
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from app.core.detector import YoloDetector
from app.core.extractor import ArcFaceExtractor
from app.core.feature_db import FeatureDB
from app.config.settings import (
    USER_DB_PATH, CHECKIN_RECORD_PATH, DATASET_DIR,CHECKIN_START, CHECKIN_END, CHECKOUT_START, CHECKOUT_END,
    CHECKOUT_NORMAL, LATE_THRESHOLD, EARLY_THRESHOLD
)
from app.core.db_connection import DB, create_checkin_table

class FaceRecognitionSystem:
    def __init__(self):
        self.detector = YoloDetector()
        self.extractor = ArcFaceExtractor()
        self.db = FeatureDB()
        self.user_db: Dict[str, Dict[str, str]] = self._load_user_db()
        self.checkin_records: Dict[str, Dict[str, str]] = self._load_checkin_records()

    # 数据持久化
    def _load_user_db(self) -> Dict:
        """加载用户ID-姓名映射（从MySQL数据库）"""
        try:
            # 先从MySQL加载
            query = "SELECT user_id, name FROM users"
            result = DB.execute_query(query)
            
            if result:
                user_db = {}
                for row in result:
                    user_db[row['user_id']] = {
                        "name": row['name']
                    }
                return user_db
            
            # 如果MySQL中没有数据，尝试从JSON文件加载（兼容旧数据）
            if not USER_DB_PATH.exists():
                return {}
            
            with open(USER_DB_PATH, "r", encoding="utf-8") as f:
                user_db = json.load(f)
                # 将JSON数据同步到MySQL
                self._sync_user_db_to_mysql(user_db)
                return user_db
                
        except Exception as e:
            print(f"❌ 用户数据库加载失败: {e}")
            # 加载失败时，尝试从JSON文件加载
            if USER_DB_PATH.exists():
                try:
                    with open(USER_DB_PATH, "r", encoding="utf-8") as f:
                        return json.load(f)
                except:
                    pass
            return {}

    def _sync_user_db_to_mysql(self, user_db: Dict):
        """将用户数据同步到MySQL数据库"""
        try:
            for user_id, info in user_db.items():
                query = "INSERT IGNORE INTO users (user_id, name) VALUES (%s, %s)"
                DB.execute_update(query, (user_id, info['name']))
        except Exception as e:
            print(f"❌ 同步用户数据到MySQL失败: {e}")

    def _save_user_db(self):
        """保存用户数据库（同时保存到JSON和MySQL）"""
        # 保存到JSON文件（兼容旧版本）
        with open(USER_DB_PATH, "w", encoding="utf-8") as f:
            json.dump(self.user_db, f, ensure_ascii=False, indent=2)
        
        # 保存到MySQL数据库
        self._sync_user_db_to_mysql(self.user_db)

    def _load_checkin_records(self) -> Dict:
        """加载签到记录（从MySQL数据库）"""
        try:
            # 从MySQL加载签到记录（只加载今天的）
            today = datetime.now().strftime("%Y_%m_%d")
            table_name = f"checkin_{today}"
            
            # 确保今天的表存在
            create_checkin_table(table_name)
            
            # 查询今天的签到记录
            query = f"SELECT user_id, name, status, check_time FROM {table_name}"
            result = DB.execute_query(query)
            
            checkin_records = {}
            if result:
                for row in result:
                    user_id = row['user_id']
                    name = row['name']
                    status = row['status']
                    check_time = row['check_time'].strftime("%Y-%m-%d %H:%M:%S")
                    date = check_time[:10]
                    
                    if user_id not in checkin_records:
                        checkin_records[user_id] = {
                            "name": name,
                            "records": {}
                        }
                    
                    if date not in checkin_records[user_id]["records"]:
                        checkin_records[user_id]["records"][date] = {}
                    
                    checkin_records[user_id]["records"][date][status] = check_time
            
            return checkin_records
        except Exception as e:
            print(f"❌ 签到记录加载失败: {e}")
            # 加载失败时，尝试从JSON文件加载
            if CHECKIN_RECORD_PATH.exists():
                try:
                    with open(CHECKIN_RECORD_PATH, "r", encoding="utf-8") as f:
                        return json.load(f)
                except:
                    pass
            return {}

    def _save_checkin_records(self):
        """保存签到记录（只保存到JSON文件用于兼容，主要数据存储在MySQL）"""
        with open(CHECKIN_RECORD_PATH, "w", encoding="utf-8") as f:
            json.dump(self.checkin_records, f, ensure_ascii=False, indent=2)

    # 用户管理
    def get_user_id_by_name(self, name: str) -> Optional[str]:
        """通过姓名查用户ID"""
        matches = [uid for uid, info in self.user_db.items() if info["name"] == name]
        if not matches:
            similar = [info["name"] for info in self.user_db.values() if name in info["name"]]
            if similar:
                print(f"⚠️ 未找到{name}，相似姓名: {similar}")
            return None
        return matches[0]

    def is_user_exist(self, user_id: str) -> bool:
        """检查用户ID是否存在"""
        return str(user_id) in self.user_db

    # 人脸录入
    def register_face(self, user_id: str, name: str, img_path: str) -> Tuple[bool, str]:
        """录入人脸特征"""
        user_id_str = str(user_id)
        # 检查用户ID冲突
        if self.is_user_exist(user_id_str):
            existing_name = self.user_db[user_id_str]["name"]
            if existing_name != name:
                return False, f"ID{user_id_str}已存在（姓名：{existing_name}），无法覆盖"

        # 检查图片
        if not DATASET_DIR.exists():
            DATASET_DIR.mkdir(parents=True, exist_ok=True)
        if not cv2.imread(img_path):
            return False, f"图片无效: {img_path}"

        # 检测人脸
        img = cv2.imread(img_path)
        face_boxes = self.detector.detect(img)
        if len(face_boxes) != 1:
            return False, f"需1张人脸，实际检测到{len(face_boxes)}张"

        # 提取特征
        x1, y1, x2, y2, _ = face_boxes[0]
        h, w = y2 - y1, x2 - x1
        x1_exp = max(0, x1 - int(0.1 * w))
        y1_exp = max(0, y1 - int(0.1 * h))
        x2_exp = min(img.shape[1], x2 + int(0.1 * w))
        y2_exp = min(img.shape[0], y2 + int(0.1 * h))
        face_img = img[y1_exp:y2_exp, x1_exp:x2_exp]

        try:
            feature = self.extractor.extract_feature(face_img)
            self.db.save_feature(name, feature)

            # 保存用户信息
            self.user_db[user_id_str] = {"name": name}
            self._save_user_db()

            # 保存人脸样本
            sample_count = len([n for n in self.db.names if n == name])
            sample_path = DATASET_DIR / f"{name}_{user_id_str}_sample{sample_count}.jpg"
            cv2.imwrite(str(sample_path), face_img)

            return True, f"录入成功（第{sample_count}个样本）"
        except Exception as e:
            return False, f"录入失败: {str(e)}"

    # 人脸识别
    def recognize_face(self, img_path: str, threshold: float = 0.6) -> Tuple[str, List[Dict], str]:
        """识别图片中的人脸"""
        if not cv2.imread(img_path):
            return "error", [], f"图片无效: {img_path}"

        img = cv2.imread(img_path)
        face_boxes = self.detector.detect(img)
        if not face_boxes:
            return "no_face", [], "未检测到人脸"

        results = []
        for box in face_boxes:
            x1_orig, y1_orig, x2_orig, y2_orig, _ = box
            h, w = y2_orig - y1_orig, x2_orig - x1_orig
            x1_exp = max(0, x1_orig - int(0.1 * w))
            y1_exp = max(0, y1_orig - int(0.1 * h))
            x2_exp = min(img.shape[1], x2_orig + int(0.1 * w))
            y2_exp = min(img.shape[0], y2_orig + int(0.1 * h))
            face_img = img[y1_exp:y2_exp, x1_exp:x2_exp]

            try:
                feature = self.extractor.extract_feature(face_img)
                name, similarity = self.db.match_feature(feature, threshold)

                if name != "陌生人":
                    user_id = self.get_user_id_by_name(name)
                    if user_id:
                        checkin_success, checkin_msg = self.checkin(user_id, name)
                    else:
                        checkin_msg = f"未找到{name}的用户ID"
                else:
                    checkin_msg = "未匹配到有效用户"

                results.append({
                    "name": name,
                    "similarity": similarity,
                    "bbox": (x1_exp, y1_exp, x2_exp, y2_exp),
                    "original_bbox": (x1_orig, y1_orig, x2_orig, y2_orig),
                    "checkin_msg": checkin_msg
                })
            except Exception as e:
                results.append({
                    "name": "识别失败",
                    "similarity": 0.0,
                    "bbox": (x1_exp, y1_exp, x2_exp, y2_exp),
                    "original_bbox": (x1_orig, y1_orig, x2_orig, y2_orig),
                    "checkin_msg": f"识别失败: {str(e)}"
                })

        return "success", results, f"共检测到{len(face_boxes)}张人脸"

    # 签到管理
    def checkin(self, user_id: str, name: str) -> Tuple[bool, str]:
        """签到/签退（自动判断状态+去重，兼容旧数据）"""
        user_id_str = str(user_id)
        detect_time = datetime.now()
        # 1. 获取考勤状态（非考勤时段直接返回）
        status = self._get_attendance_status(user_id_str, detect_time)
        if not status:
            return False, f"当前时间{detect_time.strftime('%H:%M')}不在考勤时段，无法{status}"

        # 2. 初始化用户记录（兼容旧结构→新结构）
        if user_id_str not in self.checkin_records:
            # 新结构：{user_id: {"name": 姓名, "records": {日期: {状态: 时间}}}}
            self.checkin_records[user_id_str] = {
                "name": name,
                "records": {}
            }
        user_record = self.checkin_records[user_id_str]

        # 3. 检查今日是否已存在该状态（去重）
        today = detect_time.strftime("%Y-%m-%d")
        if today not in user_record["records"]:
            user_record["records"][today] = {}
        today_records = user_record["records"][today]

        if status in today_records:
            return False, f"今日已{status}（{today_records[status]}），无需重复操作"

        # 4. 保存到MySQL数据库
        time_str = detect_time.strftime("%Y-%m-%d %H:%M:%S")
        today_table = detect_time.strftime("%Y_%m_%d")
        table_name = f"checkin_{today_table}"
        
        # 确保今天的表存在
        create_checkin_table(table_name)
        
        # 插入签到记录
        query = f"INSERT INTO {table_name} (user_id, name, status, check_time) VALUES (%s, %s, %s, %s)"
        params = (user_id_str, name, status, detect_time)
        affected_rows = DB.execute_update(query, params)
        
        if affected_rows is None:
            return False, f"{status}失败 | 数据库操作错误"

        # 5. 同时更新内存和JSON文件（兼容旧结构）
        today_records[status] = time_str
        self._save_checkin_records()

        # 6. 返回结果
        return True, f"{status}成功 | 时间：{time_str}"

    def get_checkin_stats(self) -> Dict:
        """获取签到统计（含迟到/早退状态）"""
        all_users = [{"id": uid, "name": info["name"]} for uid, info in self.user_db.items()]
        checked_records = []
        unchecked_users = []
        today = datetime.now().strftime("%Y-%m-%d")
        today_table = datetime.now().strftime("%Y_%m_%d")
        table_name = f"checkin_{today_table}"

        # 确保今天的表存在
        create_checkin_table(table_name)
        
        # 从MySQL获取今天的签到记录
        query = f"SELECT user_id, name, status, check_time FROM {table_name}"
        result = DB.execute_query(query)
        
        # 构建MySQL中的签到记录映射
        mysql_checked_map = {}
        if result:
            for row in result:
                user_id = row['user_id']
                if user_id not in mysql_checked_map:
                    mysql_checked_map[user_id] = {
                        "name": row['name'],
                        "status": {}
                    }
                status = row['status']
                check_time = row['check_time'].strftime("%Y-%m-%d %H:%M:%S")
                mysql_checked_map[user_id]["status"][status] = check_time
        
        # 结合内存中的记录和MySQL中的记录
        for user in all_users:
            uid = user["id"]
            if uid in mysql_checked_map:
                # 使用MySQL中的记录
                checked_records.append({
                    "id": uid,
                    "name": mysql_checked_map[uid]["name"],
                    "status": mysql_checked_map[uid]["status"]
                })
            elif uid in self.checkin_records:
                # 使用内存中的记录（兼容旧数据）
                user_record = self.checkin_records[uid]
                if "records" in user_record and today in user_record["records"]:
                    today_status = user_record["records"][today]
                    checked_records.append({
                        "id": uid,
                        "name": user_record["name"],
                        "status": today_status
                    })
                else:
                    checked_records.append({
                        "id": uid,
                        "name": user_record["name"],
                        "status": {"签到": user_record["time"]}
                    })
            else:
                unchecked_users.append(user)

        return {
            "total": len(all_users),
            "checked_count": len(checked_records),
            "checked_list": checked_records,
            "unchecked_list": unchecked_users,
            # 新增：按状态统计
            "status_stats": {
                "签到": len([r for r in checked_records if "签到" in r["status"]]),
                "迟到": len([r for r in checked_records if "迟到" in r["status"]]),
                "签退": len([r for r in checked_records if "签退" in r["status"]]),
                "早退": len([r for r in checked_records if "早退" in r["status"]])
            }
        }
# ========== 新增：时间解析函数 ==========
    def _parse_time_str(self, time_str: str) -> datetime:
        """把"HH:MM"字符串转成当天的datetime对象（用于时间对比）"""
        today = datetime.now().date()
        time_obj = datetime.strptime(time_str, "%H:%M").time()
        return datetime.combine(today, time_obj)

        # ========== 新增：考勤状态判断函数 ==========

    def _get_attendance_status(self, user_id: str, detect_time: datetime = None) -> str:
        """
        根据识别时间判断考勤状态（适配你的数据结构）
        :param user_id: 用户ID（你的核心标识）
        :param detect_time: 识别时间（默认当前时间）
        :return: 状态（签到/签退/迟到/早退/""）
        """
        if not detect_time:
            detect_time = datetime.now()

        # 1. 解析考勤时段（转成当天的时间对象）
        checkin_start = self._parse_time_str(CHECKIN_START)
        checkin_end = self._parse_time_str(CHECKIN_END) + timedelta(minutes=LATE_THRESHOLD)
        checkout_start = self._parse_time_str(CHECKOUT_START)
        checkout_end = self._parse_time_str(CHECKOUT_END)
        checkout_normal = self._parse_time_str(CHECKOUT_NORMAL) - timedelta(minutes=EARLY_THRESHOLD)

        # 2. 获取该用户今日已有记录（避免重复）
        today = detect_time.strftime("%Y-%m-%d")
        user_record = self.checkin_records.get(str(user_id), {})
        # 兼容旧数据结构 + 新状态结构
        if "records" in user_record:  # 新结构：有日期和状态
            today_records = user_record["records"].get(today, {})
            has_checkin = any(s in today_records for s in ["签到", "迟到"])
            has_checkout = any(s in today_records for s in ["签退", "早退"])
        else:  # 旧结构：只有签到时间
            has_checkin = "time" in user_record  # 旧数据默认是签到
            has_checkout = False

        # 3. 按时间区间判断状态
        if checkin_start <= detect_time <= checkin_end:
            if not has_checkin:  # 未签到过
                if detect_time <= self._parse_time_str(CHECKIN_END):
                    return "签到"
                else:
                    return "迟到"
        elif checkout_start <= detect_time <= checkout_end:
            if not has_checkout:  # 未签退过
                if detect_time >= checkout_normal:
                    return "签退"
                else:
                    return "早退"
        # 非考勤时段返回空
        return ""
    def reset_checkin(self) -> Tuple[bool, str]:
        """重置签到记录"""
        self.checkin_records.clear()
        self._save_checkin_records()
        return True, "签到记录已重置"