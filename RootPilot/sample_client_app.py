"""
Sample external Flask client app for generating backend errors and sending logs to RootPilot AI.
"""
import os
import random
import time
from datetime import datetime

import requests
from flask import Flask, jsonify

app = Flask(__name__)
ROOTPILOT_URL = os.getenv("ROOTPILOT_URL", "http://localhost:5000/api/external")
SERVICE_NAME = os.getenv("SERVICE_NAME", "ecommerce-api")


def send_event(path: str, payload: dict):
    try:
        response = requests.post(f"{ROOTPILOT_URL}/{path}", json=payload, timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as error:
        print(f"Failed to send event to RootPilot: {error}")
        return None


def generate_error_message():
    examples = [
        {
            "level": "ERROR",
            "message": "ModuleNotFoundError: No module named flask",
            "stack_trace": "Traceback (most recent call last):\n  File \"app.py\", line 42, in <module>\n    from flask import Flask\nModuleNotFoundError: No module named flask",
            "cpu": 15,
            "memory": 35
        },
        {
            "level": "ERROR",
            "message": "ERROR: Database connection timeout after 30s",
            "stack_trace": "TimeoutError: database connection timed out after 30000ms\n  File \"db.py\", line 88, in query_database\n    connection.execute(query)",
            "cpu": 75,
            "memory": 68
        },
        {
            "level": "ERROR",
            "message": "ERROR: CORS policy blocked request from https://frontend.app",
            "stack_trace": "CORSError: Cross-Origin Request Blocked: The Same Origin Policy disallows reading the remote resource at /api/cart.",
            "cpu": 25,
            "memory": 44
        }
    ]
    return random.choice(examples)


@app.route("/simulate/log", methods=["POST"])
def simulate_log():
    payload = generate_error_message()
    payload["service"] = SERVICE_NAME
    payload["timestamp"] = datetime.now().isoformat()
    payload["environment"] = "staging"
    result = send_event("logs", payload)
    return jsonify({"sent": payload, "response": result})


@app.route("/simulate/metrics", methods=["POST"])
def simulate_metrics():
    payload = {
        "service": SERVICE_NAME,
        "level": "WARN",
        "message": "High CPU and memory usage detected in ecommerce-api",
        "cpu": random.randint(85, 98),
        "memory": random.randint(80, 96),
        "timestamp": datetime.now().isoformat(),
        "environment": "production"
    }
    result = send_event("metrics", payload)
    return jsonify({"sent": payload, "response": result})


@app.route("/simulate/error", methods=["POST"])
def simulate_error():
    error_payload = {
        "service": SERVICE_NAME,
        "level": "ERROR",
        "message": "Authentication failed for user session token",
        "stack_trace": "AuthenticationError: Invalid token provided\n  File \"auth.py\", line 52, in validate_token\n    raise AuthenticationError('Invalid token')",
        "cpu": 30,
        "memory": 42,
        "timestamp": datetime.now().isoformat(),
        "environment": "production"
    }
    result = send_event("errors", error_payload)
    return jsonify({"sent": error_payload, "response": result})


@app.route("/demo", methods=["GET"])
def demo_flow():
    log_response = send_event("logs", {
        "service": SERVICE_NAME,
        "level": "ERROR",
        "message": "ModuleNotFoundError: No module named flask",
        "stack_trace": "Traceback (most recent call last):\n  File \"app.py\", line 10, in <module>\n    from flask import Flask\nModuleNotFoundError: No module named flask",
        "cpu": 20,
        "memory": 30,
        "timestamp": datetime.now().isoformat(),
        "environment": "development"
    })

    metrics_response = send_event("metrics", {
        "service": SERVICE_NAME,
        "level": "WARN",
        "message": "CPU sustained above 92% and memory above 88% for 5 minutes.",
        "cpu": 93,
        "memory": 89,
        "timestamp": datetime.now().isoformat(),
        "environment": "production"
    })

    error_response = send_event("errors", {
        "service": SERVICE_NAME,
        "level": "ERROR",
        "message": "500 Internal Server Error: Unhandled exception in /api/checkout",
        "stack_trace": "RuntimeError: Checkout service failed\n  File \"checkout.py\", line 120, in process_payment\n    raise RuntimeError('checkout failure')",
        "cpu": 76,
        "memory": 67,
        "timestamp": datetime.now().isoformat(),
        "environment": "production"
    })

    return jsonify({
        "status": "success",
        "log_response": log_response,
        "metrics_response": metrics_response,
        "error_response": error_response
    })


if __name__ == "__main__":
    app.run(port=8001, debug=True)
