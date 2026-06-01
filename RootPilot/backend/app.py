"""
RootPilot AI - Main Flask Application
AI-powered incident root cause analyzer for SRE teams
"""

import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routes
from routes.metrics import metrics_bp
from routes.incidents import incidents_bp
from routes.logs import logs_bp
from routes.external import external_bp
from routes.ai_analysis import ai_analysis_bp
from routes.project import project_bp
from services.traffic_simulator import traffic_simulator

# Create Flask app
app = Flask(__name__)

# Enable CORS
CORS(app)

# Configuration
app.config["JSON_SORT_KEYS"] = False
app.config["ENV"] = os.getenv("FLASK_ENV", "production")

# Register blueprints
app.register_blueprint(metrics_bp)
app.register_blueprint(incidents_bp)
app.register_blueprint(logs_bp)
app.register_blueprint(external_bp)
app.register_blueprint(ai_analysis_bp)
app.register_blueprint(project_bp)

@app.route("/", methods=["GET"])
def index():
    """API Health Check"""
    return jsonify({
        "status": "success",
        "message": "RootPilot API is running",
        "version": "1.0.0",
        "service": "RootPilot - Incident Monitoring"
    })

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": __import__("datetime").datetime.now().isoformat()
    })

@app.route("/api/health", methods=["GET"])
def api_health():
    """API health check alias"""
    return health()

@app.route("/api/info", methods=["GET"])
def api_info():
    """API information"""
    return jsonify({
        "status": "success",
        "api_name": "RootPilot",
        "version": "1.0.0",
        "endpoints": {
            "metrics": "/api/metrics",
            "incidents": "/api/incidents",
            "external": "/api/external"
        }
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "status": "error",
        "message": "Endpoint not found",
        "error": str(error)
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        "status": "error",
        "message": "Internal server error",
        "error": str(error)
    }), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() in {"1", "true", "yes"}
    
    # Auto-generated external traffic is disabled to avoid incident spam.
    # if not debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
    #     traffic_simulator.start()

    print(f"RootPilot AI Server starting on port {port}")
    print(f"API available at http://localhost:{port}")
    print(f"Flask debug/reload is {'enabled' if debug else 'disabled'}")
    print(f"Request timeout: 120 seconds")
    
    app.run(
        host="0.0.0.0",
        port=port,
        debug=debug,
        use_reloader=debug,
        threaded=True  # Enable thread-per-request
    )