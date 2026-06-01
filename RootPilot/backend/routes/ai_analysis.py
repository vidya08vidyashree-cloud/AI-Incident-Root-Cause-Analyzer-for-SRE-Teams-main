"""
AI Analysis API Routes
"""
from flask import Blueprint, jsonify, request
from services import ai_service
from services.simulator import simulator

ai_analysis_bp = Blueprint("ai_analysis", __name__, url_prefix="/api/ai")

@ai_analysis_bp.route("/analyze/<incident_id>", methods=["GET"])
def analyze_incident(incident_id):
    """Analyze an incident using AI"""
    
    # Get incident data
    incidents = simulator.get_all_incidents()
    incident = next((inc for inc in incidents if inc["id"] == incident_id), None)
    
    if not incident:
        return jsonify({
            "status": "error",
            "message": "Incident not found"
        }), 404
    
    # Analyze with AI
    analysis = ai_service.analyze_incident(incident)
    
    return jsonify({
        "status": "success",
        "incident_id": incident_id,
        "analysis": analysis
    })

@ai_analysis_bp.route("/chat", methods=["POST"])
def chat_with_expert():
    """Chat with AI SRE expert"""
    
    data = request.get_json() or {}
    messages = data.get("messages", [])
    
    if not messages:
        return jsonify({
            "status": "error",
            "message": "No messages provided"
        }), 400
    
    # Chat with AI
    response = ai_service.chat_with_expert(messages)
    
    return jsonify({
        "status": "success",
        "response": response
    })

@ai_analysis_bp.route("/debug", methods=["POST"])
def debug_external_event():
    """Analyze an external event for root cause and code fixes."""
    data = request.get_json() or {}
    event = data.get("event") or data.get("incident")

    if not event:
        return jsonify({
            "status": "error",
            "message": "Event payload is required"
        }), 400

    analysis = ai_service.analyze_external_event(event)
    return jsonify({
        "status": "success",
        "data": analysis
    })

@ai_analysis_bp.route("/summary", methods=["GET"])
def get_ai_summary():
    """Get AI-generated summary of all incidents"""
    
    incidents = simulator.get_active_incidents()
    
    if not incidents:
        return jsonify({
            "status": "success",
            "summary": "No active incidents detected. All systems operational.",
            "incident_count": 0
        })
    
    # Generate summary based on active incidents
    incident_types = [inc.get("type", "unknown") for inc in incidents]
    
    summary = f"Currently monitoring {len(incidents)} active incidents: {', '.join(set(incident_types))}. Analyzing root causes and generating recommendations."
    
    return jsonify({
        "status": "success",
        "summary": summary,
        "incident_count": len(incidents),
        "incidents": incidents
    })

@ai_analysis_bp.route("/recommendations", methods=["GET"])
def get_recommendations():
    """Get AI-generated recommendations"""
    
    incident_id = request.args.get("incident_id")
    
    if incident_id:
        # Get specific incident recommendations
        incidents = simulator.get_all_incidents()
        incident = next((inc for inc in incidents if inc["id"] == incident_id), None)
        
        if not incident:
            return jsonify({
                "status": "error",
                "message": "Incident not found"
            }), 404
        
        analysis = ai_service.analyze_incident(incident)
        recommendations = analysis.get("analysis", {}).get("recommended_fixes", [])
    else:
        # Get general recommendations
        recommendations = [
            "Implement automated incident detection",
            "Set up comprehensive monitoring across all services",
            "Establish clear runbooks for common incidents",
            "Implement automated remediation for known issues",
            "Regular chaos engineering tests"
        ]
    
    return jsonify({
        "status": "success",
        "recommendations": recommendations
    })

@ai_analysis_bp.route("/predict", methods=["GET"])
def predict_incidents():
    """Predict potential incidents"""
    
    predictions = [
        {
            "service": "payment-api",
            "prediction": "High CPU usage expected in 2 hours based on traffic patterns",
            "confidence": 0.78,
            "recommended_action": "Pre-scale service to 5 replicas"
        },
        {
            "service": "database-service",
            "prediction": "Connection pool exhaustion likely due to increased query load",
            "confidence": 0.65,
            "recommended_action": "Increase connection pool size"
        }
    ]
    
    return jsonify({
        "status": "success",
        "predictions": predictions
    })

@ai_analysis_bp.route("/explain/<incident_id>", methods=["GET"])
def explain_incident(incident_id):
    """Get human-readable explanation of incident"""
    
    incidents = simulator.get_all_incidents()
    incident = next((inc for inc in incidents if inc["id"] == incident_id), None)
    
    if not incident:
        return jsonify({
            "status": "error",
            "message": "Incident not found"
        }), 404
    
    analysis = ai_service.analyze_incident(incident)
    explanation = analysis.get("analysis", {}).get("technical_explanation", "")
    
    return jsonify({
        "status": "success",
        "incident_id": incident_id,
        "explanation": explanation,
        "summary": analysis.get("analysis", {}).get("executive_summary", "")
    })
