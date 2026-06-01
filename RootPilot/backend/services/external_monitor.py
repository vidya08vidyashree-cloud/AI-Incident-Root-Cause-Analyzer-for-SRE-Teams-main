"""
External Monitoring Service
"""
from datetime import datetime
from typing import Dict, Any, List
import re

from services.simulator import simulator
from services.alert_engine import alert_engine
from services import ai_service

class ExternalMonitoringService:
    """Handles logs, metrics, and error ingestion from external services."""

    ISSUE_PATTERNS = [
        ("database_timeout", r"timeout|connection pool|db connection|query timeout|database.*timeout"),
        ("api_failure", r"500|internal server error|unhandled exception|service unavailable|api failure|circuit breaker"),
        ("authentication_error", r"authentication failed|invalid credentials|auth failed|unauthorized|forbidden|permission denied"),
        ("memory_leak", r"memory leak|out of memory|oom|heap exhaustion|allocated but never released"),
        ("high_cpu_usage", r"cpu usage|high cpu|cpu spike|processor utilization"),
        ("deployment_failure", r"deployment failed|container failed|image pull|killed by|crashloopbackoff|crash loop"),
        ("missing_dependency", r"modulenotfounderror|cannot import|no module named|import error|dependency .* missing"),
        ("invalid_route", r"404 not found|no route|not found|invalid api route|endpoint .* not found"),
        ("cors_issue", r"cors|cross origin request|access-control-allow-origin|cross-origin request"),
        ("rate_limiting", r"rate limit|too many requests|429|request quota"),
        ("server_crash", r"segmentation fault|core dumped|crash|panic|fatal error|unexpected shutdown"),
    ]

    CORRECTION_TEMPLATES = {
        "database_timeout": {
            "summary": "Database connection pool exhaustion or slow queries are likely causing timeouts.",
            "code": "# Increase database connection pool and improve query efficiency\nDATABASE_POOL_SIZE=50\nDATABASE_TIMEOUT=30\n\n# Example Python SQLAlchemy config\nengine = create_engine(\n    DATABASE_URL,\n    pool_size=50,\n    max_overflow=20,\n    pool_timeout=30\n)"
        },
        "api_failure": {
            "summary": "The service is returning 5xx failures due to an unhandled exception or downstream outage.",
            "code": "# Example Flask error handling\nfrom flask import Flask, jsonify\n\napp = Flask(__name__)\n\n@app.errorhandler(Exception)\ndef handle_error(error):\n    response = {\n        'error': str(error),\n        'message': 'Internal server error occurred'\n    }\n    return jsonify(response), 500"
        },
        "authentication_error": {
            "summary": "Authentication is failing because credentials or auth headers are missing or invalid.",
            "code": "# Example auth validation in Flask\nfrom flask import request, abort\n\n@app.before_request\ndef check_auth():\n    token = request.headers.get('Authorization')\n    if not token or token != 'Bearer expected_token':\n        abort(401, 'Invalid authentication token')"
        },
        "memory_leak": {
            "summary": "A memory leak is suspected in the application due to increasing heap usage or unreleased resources.",
            "code": "# Example Python memory leak mitigation\nfrom functools import lru_cache\n\n@lru_cache(maxsize=1024)\ndef expensive_operation(key):\n    ...\n\n# Profile allocations and avoid building large lists in memory"
        },
        "missing_dependency": {
            "summary": "A Python package is missing from the environment and needs to be installed.",
            "code": "# Install missing dependency\npip install flask\n\n# requirements.txt\nFlask==2.3.3"
        },
        "cors_issue": {
            "summary": "Cross-origin requests are blocked by missing CORS headers.",
            "code": "from flask import Flask\nfrom flask_cors import CORS\n\napp = Flask(__name__)\nCORS(app)"
        }
    }

    def __init__(self):
        self.events: List[Dict[str, Any]] = []
        self.event_counter = 0

    def _find_existing_incident(self, issue_type: str, service: str):
        active_incidents = simulator.get_active_incidents()
        return next(
            (
                inc for inc in active_incidents
                if inc.get("type") == issue_type and service in inc.get("affected_services", [])
            ),
            None
        )

    def _append_event_to_incident(self, incident: Dict[str, Any], event: Dict[str, Any]) -> None:
        incident["logs"].append(event["message"])
        incident["logs"] = incident["logs"][-12:]
        incident["description"] = event["message"]
        incident["severity"] = "CRITICAL" if "CRITICAL" in (incident["severity"], event["severity"]) else incident["severity"]
        incident["timestamp"] = event["timestamp"]

        incident_metrics = incident.get("metrics", {})
        for metric in ["cpu", "memory", "latency", "error_rate", "requests_per_minute"]:
            if event.get(metric) is not None:
                incident_metrics[metric] = max(incident_metrics.get(metric, 0), event[metric])
        incident["metrics"] = incident_metrics

    def ingest_event(self, payload: Dict[str, Any], source: str = "log") -> Dict[str, Any]:
        payload = self._normalize_payload(payload)
        service_name = payload.get("service")

        self.event_counter += 1
        event_id = f"EVT-{self.event_counter:05d}"
        issue_type = self._detect_issue_type(payload)
        severity = self._determine_severity(payload, issue_type)
        root_cause = self._build_root_cause(issue_type, payload)
        corrected_code = self._build_corrected_code(issue_type, payload)

        event = {
            "id": event_id,
            "service": service_name,
            "source": source,
            "timestamp": payload.get("timestamp") or datetime.now().isoformat(),
            "level": payload.get("level", "INFO").upper(),
            "message": payload.get("message", "No message provided."),
            "stack_trace": payload.get("stack_trace"),
            "cpu": payload.get("cpu"),
            "memory": payload.get("memory"),
            "issue_type": issue_type,
            "severity": severity,
            "root_cause": root_cause,
            "corrected_code": corrected_code,
            "confidence_score": payload.get("confidence_score", 87),
            "status": "open"
        }

        self.events.insert(0, event)
        self.events = self.events[:200]

        existing_incident = self._find_existing_incident(event["issue_type"], event["service"])

        if existing_incident:
            self._append_event_to_incident(existing_incident, event)
            event["incident_id"] = existing_incident["id"]

        # External events are stored, but we do not create new incidents automatically.
        return event

    def get_live_feed(self, limit: int = 20) -> List[Dict[str, Any]]:
        return self.events[:limit]

    def _normalize_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        normalized = {
            "service": payload.get("service") or "unknown",
            "level": payload.get("level", "INFO").upper(),
            "message": payload.get("message", ""),
            "stack_trace": payload.get("stack_trace"),
            "cpu": payload.get("cpu"),
            "memory": payload.get("memory"),
            "timestamp": payload.get("timestamp") or datetime.now().isoformat(),
            "environment": payload.get("environment", "production"),
            "category": payload.get("category", "external")
        }
        return normalized

    def _detect_issue_type(self, payload: Dict[str, Any]) -> str:
        candidate = f"{payload.get('message', '')} {payload.get('stack_trace', '')}".lower()
        for issue_type, pattern in self.ISSUE_PATTERNS:
            if re.search(pattern, candidate):
                return issue_type

        if payload.get("cpu") and payload["cpu"] >= 90:
            return "high_cpu_usage"
        if payload.get("memory") and payload["memory"] >= 90:
            return "memory_leak"

        return "api_failure"

    def _determine_severity(self, payload: Dict[str, Any], issue_type: str) -> str:
        if payload.get("level") == "ERROR":
            return "CRITICAL"
        if issue_type in ["database_timeout", "memory_leak", "authentication_error", "deployment_failure", "server_crash"]:
            return "HIGH"
        if issue_type in ["invalid_route", "cors_issue", "missing_dependency", "rate_limiting"]:
            return "MEDIUM"
        return "LOW"

    def _build_root_cause(self, issue_type: str, payload: Dict[str, Any]) -> str:
        template = self.CORRECTION_TEMPLATES.get(issue_type)
        if template:
            return template["summary"]
        return f"Detected an issue of type {issue_type}. Review the application logs and error stack for deeper context."

    def _build_corrected_code(self, issue_type: str, payload: Dict[str, Any]) -> str:
        template = self.CORRECTION_TEMPLATES.get(issue_type)
        if template:
            return template["code"]
        return "# Review the error message and add the appropriate fix for the service configuration or dependency issue."

    def analyze_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        return ai_service.analyze_external_event(event_data)


external_monitor = ExternalMonitoringService()
