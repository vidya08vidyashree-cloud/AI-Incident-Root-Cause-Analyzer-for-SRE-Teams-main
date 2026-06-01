"""
External ingestion routes for logs, metrics, and errors.
"""
from flask import Blueprint, jsonify, request
from services.external_monitor import external_monitor
from services.alert_engine import alert_engine
from services.simulator import simulator

external_bp = Blueprint("external", __name__, url_prefix="/api/external")

@external_bp.route("/logs", methods=["POST"])
def ingest_logs():
    data = request.get_json() or {}

    if not data:
        return jsonify({
            "status": "error",
            "message": "Payload is required"
        }), 400

    event = external_monitor.ingest_event(data, source="logs")

    return jsonify({
        "status": "success",
        "data": event,
        "message": "External log ingested"
    })

@external_bp.route("/metrics", methods=["POST"])
def ingest_metrics():
    data = request.get_json() or {}

    if not data:
        return jsonify({
            "status": "error",
            "message": "Payload is required"
        }), 400

    event = external_monitor.ingest_event(data, source="metrics")

    return jsonify({
        "status": "success",
        "data": event,
        "message": "External metrics ingested"
    })

@external_bp.route("/errors", methods=["POST"])
def ingest_errors():
    data = request.get_json() or {}

    if not data:
        return jsonify({
            "status": "error",
            "message": "Payload is required"
        }), 400

    event = external_monitor.ingest_event(data, source="errors")

    return jsonify({
        "status": "success",
        "data": event,
        "message": "External error ingested"
    })

@external_bp.route("/feed", methods=["GET"])
def live_feed():
    limit = request.args.get("limit", 20, type=int)
    return jsonify({
        "status": "success",
        "data": external_monitor.get_live_feed(limit),
        "count": min(limit, len(external_monitor.get_live_feed(limit)))
    })

@external_bp.route("/alerts", methods=["GET"])
def alerts():
    limit = request.args.get("limit", 10, type=int)
    return jsonify({
        "status": "success",
        "data": alert_engine.get_recent_alerts(limit),
        "count": min(limit, len(alert_engine.alerts))
    })


@external_bp.route("/summary", methods=["GET"])
def summary():
    active_incident_groups = simulator.get_active_incident_groups()
    alert_summary = alert_engine.get_alert_summary()
    return jsonify({
        "status": "success",
        "summary": {
            "event_count": min(len(external_monitor.events), 60),
            "active_incidents": len(active_incident_groups),
            "active_alerts": alert_summary["active_alerts"],
            "critical_alerts": alert_summary["critical"],
            "correlated_alerts": alert_summary.get("correlated_alerts", 0),
            "unread_alerts": alert_summary["unread"]
        }
    })
