"""
Incidents API Routes
"""
from flask import Blueprint, jsonify, request
from services.simulator import simulator
from services.detector import detector, metrics_generator
from services.alert_engine import alert_engine

incidents_bp = Blueprint("incidents", __name__, url_prefix="/api/incidents")

@incidents_bp.route("", methods=["GET"])
def get_incidents():
    """Get all incidents"""
    
    incident_filter = request.args.get("filter", "all")
    
    incidents = simulator.get_all_incidents()
    
    if incident_filter == "active":
        incidents = simulator.get_active_incidents()
    elif incident_filter == "resolved":
        incidents = [inc for inc in incidents if inc["status"] == "resolved"]
    
    return jsonify({
        "status": "success",
        "data": incidents,
        "count": len(incidents)
    })

@incidents_bp.route("/active", methods=["GET"])
def get_active_incidents():
    """Get active incidents"""
    
    incidents = simulator.get_active_incidents()
    
    return jsonify({
        "status": "success",
        "data": incidents,
        "count": len(incidents)
    })


@incidents_bp.route("/cleanup", methods=["POST"])
def cleanup_incidents():
    """Clean up active incidents above the configured limit."""
    simulator.enforce_active_incident_limit()
    active_incidents = simulator.get_active_incidents()

    return jsonify({
        "status": "success",
        "message": "Active incidents cleaned up",
        "active_count": len(active_incidents),
        "data": active_incidents
    })


@incidents_bp.route("/active-grouped", methods=["GET"])
def get_active_incident_groups():
    """Get grouped active incidents"""
    grouped_incidents = simulator.get_active_incident_groups()
    return jsonify({
        "status": "success",
        "data": grouped_incidents,
        "count": len(grouped_incidents)
    })


@incidents_bp.route("/<incident_id>", methods=["GET"])
def get_incident(incident_id):
    """Get specific incident details"""
    
    incidents = simulator.get_all_incidents()
    incident = next((inc for inc in incidents if inc["id"] == incident_id), None)
    
    if not incident:
        return jsonify({
            "status": "error",
            "message": "Incident not found"
        }), 404
    
    return jsonify({
        "status": "success",
        "data": incident
    })

@incidents_bp.route("/<incident_id>/resolve", methods=["POST"])
def resolve_incident(incident_id):
    """Resolve an incident"""
    
    result = simulator.resolve_incident(incident_id)
    
    if not result:
        return jsonify({
            "status": "error",
            "message": "Incident not found"
        }), 404
    
    # Create resolution alert
    alert = alert_engine.create_alert(
        title=f"Incident {incident_id} Resolved",
        description="The incident has been successfully resolved",
        severity="low",
        service="system",
        incident_id=incident_id
    )
    
    return jsonify({
        "status": "success",
        "data": result,
        "message": "Incident resolved"
    })

@incidents_bp.route("/simulate", methods=["POST"])
def simulate_incident():
    """Simulate a new incident"""
    
    data = request.get_json() or {}
    incident_type = data.get("type")
    
    # Generate incident
    incident = simulator.generate_incident(incident_type)
    
    # Create alert
    alert = alert_engine.create_alert(
        title=incident.get("title", "Unknown Incident"),
        description=incident.get("description", ""),
        severity=incident.get("severity", "MEDIUM"),
        service=incident["affected_services"][0] if incident.get("affected_services") else "system",
        incident_id=incident.get("id")
    )
    
    return jsonify({
        "status": "success",
        "data": incident,
        "alert": alert,
        "message": "Incident simulated successfully"
    })

@incidents_bp.route("/summary", methods=["GET"])
def get_incident_summary():
    """Get incident summary"""
    
    all_incidents = simulator.get_all_incidents()
    active = simulator.get_active_incidents()
    grouped_active = simulator.get_active_incident_groups()
    
    severity_counts = {
        "CRITICAL": len([inc for inc in active if inc.get("severity") == "CRITICAL"]),
        "HIGH": len([inc for inc in active if inc.get("severity") == "HIGH"]),
        "MEDIUM": len([inc for inc in active if inc.get("severity") == "MEDIUM"]),
        "LOW": len([inc for inc in active if inc.get("severity") == "LOW"])
    }
    
    critical_failures = len([group for group in grouped_active if group.get("severity") == "CRITICAL"])
    correlated_groups = len([group for group in grouped_active if group.get("count", 1) > 1])
    
    summary = {
        "total_incidents": len(all_incidents),
        "raw_active_incidents": len(active),
        "active_incidents": len(grouped_active),
        "correlated_incident_groups": correlated_groups,
        "critical_failures": critical_failures,
        "resolved_incidents": len([inc for inc in all_incidents if inc["status"] == "resolved"]),
        "severity_breakdown": severity_counts,
        "average_resolution_time": "45 minutes",
        "mttr": "38 minutes"
    }
    
    return jsonify({
        "status": "success",
        "data": summary
    })

@incidents_bp.route("/timeline/<incident_id>", methods=["GET"])
def get_incident_timeline(incident_id):
    """Get incident timeline"""
    
    incidents = simulator.get_all_incidents()
    incident = next((inc for inc in incidents if inc["id"] == incident_id), None)
    
    if not incident:
        return jsonify({
            "status": "error",
            "message": "Incident not found"
        }), 404
    
    # Generate timeline events
    timeline = [
        {
            "time": "10:30:00",
            "event": "Deployment started",
            "type": "deployment",
            "severity": "info"
        },
        {
            "time": "10:32:15",
            "event": "CPU usage spike detected",
            "type": "metric",
            "severity": "warning"
        },
        {
            "time": "10:33:45",
            "event": f"Incident {incident_id} triggered",
            "type": "incident",
            "severity": "critical"
        },
        {
            "time": "10:34:20",
            "event": "Database connection pool exhaustion detected",
            "type": "error",
            "severity": "critical"
        },
        {
            "time": "10:35:00",
            "event": "API failures increased",
            "type": "error",
            "severity": "critical"
        },
        {
            "time": "10:36:30",
            "event": "Cascading failures detected",
            "type": "error",
            "severity": "critical"
        }
    ]
    
    return jsonify({
        "status": "success",
        "data": timeline,
        "incident_id": incident_id
    })

@incidents_bp.route("/stats", methods=["GET"])
def get_incident_stats():
    """Get incident statistics"""
    
    all_incidents = simulator.get_all_incidents()
    
    stats = {
        "total_today": len(all_incidents),
        "total_this_week": len(all_incidents),
        "avg_incidents_per_day": 2.5,
        "avg_response_time": "12 minutes",
        "avg_resolution_time": "45 minutes",
        "incident_types": {
            "database_timeout": 3,
            "memory_leak": 1,
            "api_failure": 2,
            "high_cpu_usage": 2,
            "network_latency": 1
        }
    }
    
    return jsonify({
        "status": "success",
        "data": stats
    })
