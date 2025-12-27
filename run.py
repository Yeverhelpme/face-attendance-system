import sys
import threading
from datetime import datetime
from pathlib import Path

# 强制将项目根目录加入Python搜索路径（避免导入报错）
PROJECT_ROOT = Path(__file__).parent
sys.path.append(str(PROJECT_ROOT))

# 导入核心模块
from app import app
from app.config.settings import FLASK_HOST, FLASK_PORT
from app.tasks.video_feed import process_video_feed
from app.tasks.clean_task import start_clean_task
from app.core.db_connection import DB, create_user_table, create_checkin_table

if __name__ == "__main__":
    # 1. 数据库初始化
    print("🔍 开始数据库初始化...")
    try:
        # 导入数据库配置
        from app.config.settings import MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE
        print(f"📋 数据库配置: host={MYSQL_HOST}, port={MYSQL_PORT}, db={MYSQL_DATABASE}")
        
        # 测试数据库连接
        if DB.connect():
            print("✅ 数据库连接成功")
            
            # 创建用户表
            if create_user_table():
                print("✅ 用户表创建成功")
            else:
                print("⚠️ 用户表创建失败或已存在")
            
            # 创建当日签到表
            today = datetime.now().strftime("%Y_%m_%d")
            table_name = f"checkin_{today}"
            if create_checkin_table(table_name):
                print("✅ 当日签到表创建成功")
            else:
                print("⚠️ 当日签到表创建失败或已存在")
        else:
            print("❌ 数据库连接失败")
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 2. 启动定时清理图片任务
    start_clean_task()
    print("🧹 图片清理任务已启动（每10分钟清理一次识别目录）")

    # 3. 启动视频流处理后台线程（屏幕捕获+人脸识别）
    video_thread = threading.Thread(target=process_video_feed, daemon=True)
    video_thread.start()
    print("📹 视频流处理线程已启动（实时捕获屏幕画面）")

    # 3. 打印友好的、可直接点击的访问地址（核心修改：用localhost替代0.0.0.0）
    print("\n🚀 人脸识别服务启动成功！")
    print(f"🌐 服务监听地址: http://{FLASK_HOST}:{FLASK_PORT}")
    print(f"📺 视频流可访问: http://localhost:{FLASK_PORT}/video_feed")  # 直接点这个链接就行
    print(f"💡 提示：复制上方视频流地址到Chrome/Edge浏览器，直接查看画面\n")
    # 4. 启动Flask Web服务（保持监听0.0.0.0，兼容其他设备访问）
    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=True,
        use_reloader=False  # 关闭自动重载，避免线程重复启动
    )