"""
Metrics API Routes
"""
from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
from services.detector import metrics_generator

metrics_bp = Blueprint("metrics", __name__, url_prefix="/api/metrics")

# Store metrics history
metrics_history = []

@metrics_bp.route("/current", methods=["GET"])
def get_current_metrics():
    """Get current infrastructure metrics"""
    incident_active = request.args.get("incident", "false").lower() == "true"
    metrics = metrics_generator.generate_metrics(incident_active)
    
    metrics_entry = {
        "timestamp": datetime.now().isoformat(),
        "metrics": metrics
    }
    metrics_history.append(metrics_entry)
    
    # Keep last 1000 entries
    if len(metrics_history) > 1000:
        metrics_history.pop(0)
    
    return jsonify({
        "status": "success",
        "data": metrics
    })

@metrics_bp.route("/history", methods=["GET"])
def get_metrics_history():
    """Get metrics history"""
    limit = request.args.get("limit", 100, type=int)
    
    # Return last N entries
    history = metrics_history[-limit:]
    
    return jsonify({
        "status": "success",
        "data": history,
        "count": len(history)
    })

@metrics_bp.route("/services", methods=["GET"])
def get_service_metrics():
    """Get metrics for specific services"""
    
    services = [
        {
            "name": "payment-api",
            "status": "healthy",
            "cpu": 35,
            "memory": 42,
            "latency": 145,
            "error_rate": 0.2,
            "requests": 2500,
            "instances": 3
        },
        {
            "name": "auth-service",
            "status": "healthy",
            "cpu": 28,
            "memory": 38,
            "latency": 120,
            "error_rate": 0.1,
            "requests": 1800,
            "instances": 2
        },
        {
            "name": "notification-service",
            "status": "warning",
            "cpu": 65,
            "memory": 58,
            "latency": 380,
            "error_rate": 2.5,
            "requests": 900,
            "instances": 1
        },
        {
            "name": "database-service",
            "status": "healthy",
            "cpu": 42,
            "memory": 68,
            "latency": 220,
            "error_rate": 0.5,
            "requests": 5000,
            "instances": 1
        },
        {
            "name": "analytics-service",
            "status": "healthy",
            "cpu": 31,
            "memory": 44,
            "latency": 250,
            "error_rate": 0.3,
            "requests": 1200,
            "instances": 2
        },
        {
            "name": "cache-service",
            "status": "healthy",
            "cpu": 25,
            "memory": 35,
            "latency": 50,
            "error_rate": 0.0,
            "requests": 8000,
            "instances": 3
        }
    ]
    
    return jsonify({
        "status": "success",
        "data": services,
        "count": len(services)
    })

@metrics_bp.route("/trends", methods=["GET"])
def get_trends():
    """Get metric trends"""
    
    trends = {
        "cpu": {
            "current": 42,
            "average_1h": 38,
            "trend": "up",
            "change_percent": 10.5
        },
        "memory": {
            "current": 55,
            "average_1h": 50,
            "trend": "up",
            "change_percent": 10.0
        },
        "latency": {
            "current": 180,
            "average_1h": 160,
            "trend": "up",
            "change_percent": 12.5
        },
        "error_rate": {
            "current": 0.8,
            "average_1h": 0.6,
            "trend": "up",
            "change_percent": 33.3
        },
        "requests_per_minute": {
            "current": 4200,
            "average_1h": 3800,
            "trend": "up",
            "change_percent": 10.5
        }
    }
    
    return jsonify({
        "status": "success",
        "data": trends
    })
