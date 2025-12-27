import pymysql
import pymysql.cursors
from app.config.settings import (
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, 
    MYSQL_PASSWORD, MYSQL_DATABASE, MYSQL_CHARSET
)
from typing import Optional, Dict, Any

class DatabaseConnection:
    def __init__(self):
        self.host = MYSQL_HOST
        self.port = MYSQL_PORT
        self.user = MYSQL_USER
        self.password = MYSQL_PASSWORD
        self.database = MYSQL_DATABASE
        self.charset = MYSQL_CHARSET
        self.connection: Optional[pymysql.connections.Connection] = None
        self.cursor: Optional[pymysql.cursors.Cursor] = None
    
    def connect(self) -> bool:
        """建立数据库连接"""
        try:
            # 先尝试连接到MySQL服务器（不指定数据库）
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                charset=self.charset,
                cursorclass=pymysql.cursors.DictCursor
            )
            self.cursor = self.connection.cursor()
            
            # 检查数据库是否存在
            self.cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database} CHARACTER SET {self.charset} COLLATE {self.charset}_unicode_ci")
            
            # 选择数据库
            self.cursor.execute(f"USE {self.database}")
            
            return True
        except Exception as e:
            print(f"❌ 数据库连接失败: {e}")
            return False
    
    def disconnect(self) -> None:
        """断开数据库连接"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
        except Exception as e:
            print(f"❌ 数据库断开失败: {e}")
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> Optional[list]:
        """执行查询语句"""
        try:
            if not self.connection:
                if not self.connect():
                    return None
            
            self.cursor.execute(query, params)
            result = self.cursor.fetchall()
            return result
        except Exception as e:
            print(f"❌ 查询执行失败: {query} | 错误: {e}")
            # 尝试重新连接
            if self.connect():
                try:
                    self.cursor.execute(query, params)
                    result = self.cursor.fetchall()
                    return result
                except Exception as e2:
                    print(f"❌ 重新查询执行失败: {query} | 错误: {e2}")
            return None
    
    def execute_update(self, query: str, params: Optional[tuple] = None) -> Optional[int]:
        """执行更新语句（INSERT/UPDATE/DELETE）"""
        try:
            if not self.connection:
                if not self.connect():
                    return None
            
            affected_rows = self.cursor.execute(query, params)
            self.connection.commit()
            return affected_rows
        except Exception as e:
            print(f"❌ 更新执行失败: {query} | 错误: {e}")
            if self.connection:
                self.connection.rollback()
            
            # 尝试重新连接
            if self.connect():
                try:
                    affected_rows = self.cursor.execute(query, params)
                    self.connection.commit()
                    return affected_rows
                except Exception as e2:
                    print(f"❌ 重新更新执行失败: {query} | 错误: {e2}")
                    if self.connection:
                        self.connection.rollback()
            return None
    
    def execute_many(self, query: str, params_list: list) -> Optional[int]:
        """批量执行更新语句"""
        try:
            if not self.connection:
                if not self.connect():
                    return None
            
            affected_rows = self.cursor.executemany(query, params_list)
            self.connection.commit()
            return affected_rows
        except Exception as e:
            print(f"❌ 批量执行失败: {query} | 错误: {e}")
            if self.connection:
                self.connection.rollback()
            
            # 尝试重新连接
            if self.connect():
                try:
                    affected_rows = self.cursor.executemany(query, params_list)
                    self.connection.commit()
                    return affected_rows
                except Exception as e2:
                    print(f"❌ 重新批量执行失败: {query} | 错误: {e2}")
                    if self.connection:
                        self.connection.rollback()
            return None

# 创建数据库连接单例
DB = DatabaseConnection()


def create_checkin_table(table_name: str) -> bool:
    """
    创建每日签到表
    :param table_name: 表名，格式为checkin_YYYY_MM_DD
    :return: 创建成功返回True，否则返回False
    """
    try:
        # 检查表是否已存在
        check_query = f"SHOW TABLES LIKE '{table_name}'"
        result = DB.execute_query(check_query)
        if result and len(result) > 0:
            return True  # 表已存在
        
        # 创建新表
        create_query = f"""
        CREATE TABLE {table_name} (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(50) NOT NULL,
            name VARCHAR(50) NOT NULL,
            status VARCHAR(20) NOT NULL,  -- 签到/签退/迟到/早退
            check_time DATETIME NOT NULL,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_user_id (user_id),
            INDEX idx_status (status),
            INDEX idx_check_time (check_time)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        affected_rows = DB.execute_update(create_query)
        if affected_rows is not None:
            print(f"✅ 成功创建签到表: {table_name}")
            return True
        else:
            return False
    except Exception as e:
        print(f"❌ 创建签到表失败: {e}")
        return False


def create_user_table() -> bool:
    """
    创建用户表
    :return: 创建成功返回True，否则返回False
    """
    try:
        # 检查表是否已存在
        check_query = "SHOW TABLES LIKE 'users'"
        result = DB.execute_query(check_query)
        if result and len(result) > 0:
            return True  # 表已存在
        
        # 创建用户表
        create_query = """
        CREATE TABLE users (
            user_id VARCHAR(50) PRIMARY KEY,
            name VARCHAR(50) NOT NULL,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_name (name)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        affected_rows = DB.execute_update(create_query)
        if affected_rows is not None:
            print(f"✅ 成功创建用户表")
            return True
        else:
            return False
    except Exception as e:
        print(f"❌ 创建用户表失败: {e}")
        return False

