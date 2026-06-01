"""
Logs API Routes - Live infrastructure log stream and incident correlation.
"""
from flask import Blueprint, jsonify, request
from datetime import datetime
from services.log_streamer import log_streamer

logs_bp = Blueprint("logs", __name__, url_prefix="/api/logs")

@logs_bp.route("/live", methods=["GET"])
def get_live_logs():
    """Get live streaming logs."""
    limit = request.args.get("limit", 50, type=int)
    logs = log_streamer.get_recent_logs(limit)

    return jsonify({
        "status": "success",
        "data": logs,
        "count": len(logs),
        "timestamp": datetime.now().isoformat()
    })

@logs_bp.route("/summary", methods=["GET"])
def get_logs_summary():
    """Get summary metrics for the live log stream."""
    summary = log_streamer.get_summary()

    return jsonify({
        "status": "success",
        "data": summary,
        "timestamp": datetime.now().isoformat()
    })

@logs_bp.route("/errors", methods=["GET"])
def get_error_logs():
    """Get recent error and warning logs."""
    limit = request.args.get("limit", 30, type=int)
    logs = log_streamer.get_errors(limit)

    return jsonify({
        "status": "success",
        "data": logs,
        "count": len(logs),
        "timestamp": datetime.now().isoformat()
    })

@logs_bp.route("/trends", methods=["GET"])
def get_log_trends():
    """Get AI-powered log trends."""
    trends = log_streamer.get_trends()

    return jsonify({
        "status": "success",
        "data": trends,
        "timestamp": datetime.now().isoformat()
    })
