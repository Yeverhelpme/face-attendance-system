from flask import jsonify
from app import app
from app.core.system import FaceRecognitionSystem

fr_system = FaceRecognitionSystem()

@app.route("/checkin/stats", methods=["GET"])
def checkin_stats():
    """获取签到统计"""
    try:
        stats = fr_system.get_checkin_stats()
        return jsonify({"success": True, **stats})
    except Exception as e:
        return jsonify({"success": False, "msg": f"获取统计失败: {str(e)}"}), 500

@app.route("/checkin/reset", methods=["POST"])
def reset_checkin():
    """重置签到记录"""
    try:
        success, msg = fr_system.reset_checkin()
        return jsonify({"success": success, "msg": msg})
    except Exception as e:
        return jsonify({"success": False, "msg": f"重置失败: {str(e)}"}), 500