from flask import request, jsonify, Response
from app import app
from app.tasks.video_feed import generate_mjpeg, process_video_feed
from app.utils.file import save_monitor_area

@app.route("/video_feed")
def video_feed():
    """视频流接口"""
    return Response(generate_mjpeg(), mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/set_monitor_area", methods=["POST"])
def set_monitor_area():
    """设置监控区域"""
    data = request.json
    required = ["top", "left", "width", "height"]
    if not all(k in data for k in required):
        return jsonify({"success": False, "msg": "缺少区域参数"}), 400
    save_monitor_area(data)
    return jsonify({"success": True, "msg": "监控区域已更新"})