"""
Traffic Simulator - Automatically emits synthetic service telemetry into RootPilot.
"""
import threading
import random
import time
from datetime import datetime
from typing import Dict, List

from services.external_monitor import external_monitor
from services.simulator import simulator


class ExternalTrafficSimulator:
    """Generates live service telemetry for demo and observability."""

    SERVICES = [
        "payment-api",
        "auth-service",
        "notification-service",
        "database-service",
        "analytics-service",
        "cache-service",
        "api-gateway",
        "user-service",
    ]

    LOG_TEMPLATES = [
        {
            "level": "INFO",
            "message": "Request completed successfully.",
            "cpu": 22,
            "memory": 33,
        },
        {
            "level": "WARN",
            "message": "Slow response time detected for /checkout.",
            "cpu": 68,
            "memory": 54,
        },
        {
            "level": "ERROR",
            "message": "500 Internal Server Error: Unhandled exception in payment processing.",
            "stack_trace": "Traceback (most recent call last):\n  File \"payment.py\", line 209, in process_order\n    raise RuntimeError('payment failed')\nRuntimeError: payment failed",
            "cpu": 78,
            "memory": 62,
        },
        {
            "level": "ERROR",
            "message": "Authentication failed for session token.",
            "stack_trace": "AuthenticationError: Invalid token provided\n  File \"auth.py\", line 96, in validate_token\n    raise AuthenticationError('Invalid token')",
            "cpu": 31,
            "memory": 48,
        },
        {
            "level": "WARN",
            "message": "Memory usage trending upward for cache-service.",
            "cpu": 42,
            "memory": 88,
        },
        {
            "level": "WARN",
            "message": "Database connection pool nearing capacity.",
            "cpu": 55,
            "memory": 72,
        },
    ]

    METRIC_PATTERNS = [
        {
            "message": "CPU spike detected above 90%.",
            "level": "WARN",
            "cpu": 93,
            "memory": 65,
        },
        {
            "message": "Memory pressure increasing in service pod.",
            "level": "WARN",
            "cpu": 67,
            "memory": 92,
        },
        {
            "message": "Latency above threshold on /api/orders.",
            "level": "WARN",
            "cpu": 58,
            "memory": 71,
        },
    ]

    ERROR_PATTERNS = [
        {
            "message": "Database connection timeout after 30s.",
            "level": "ERROR",
            "stack_trace": "TimeoutError: database connection timed out after 30000ms\n  File \"db.py\", line 87, in query_database\n    connection.execute(query)",
            "cpu": 82,
            "memory": 77,
        },
        {
            "message": "Service unavailable: downstream auth-service returned 503.",
            "level": "ERROR",
            "stack_trace": "ServiceUnavailableError: downstream dependency failed\n  File \"gateway.py\", line 142, in dispatch\n    raise ServiceUnavailableError('downstream failure')",
            "cpu": 71,
            "memory": 68,
        },
        {
            "message": "High error rate detected on /api/payments.",
            "level": "ERROR",
            "stack_trace": "RuntimeError: request handling failed\n  File \"payments.py\", line 123, in charge_card\n    raise RuntimeError('unexpected failure')",
            "cpu": 76,
            "memory": 79,
        },
    ]

    def __init__(self):
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.active = False

    def start(self) -> None:
        if self.active:
            return
        self.active = True
        self.thread.start()

    def _run(self) -> None:
        while self.active:
            self._emit_event()
            if random.random() < 0.25:
                simulator.maybe_resolve_incident()
            time.sleep(random.uniform(3.8, 6.5))

    def _emit_event(self) -> None:
        service = random.choice(self.SERVICES)
        payload = self._build_payload(service)
        external_monitor.ingest_event(payload, source="auto")

    def _build_payload(self, service: str) -> Dict[str, any]:
        event_type = random.random()
        base = {
            "service": service,
            "environment": random.choice(["production", "staging", "canary"]),
            "timestamp": datetime.now().isoformat(),
        }

        if event_type < 0.08:
            payload = random.choice(self.ERROR_PATTERNS).copy()
            payload.update(base)
            payload["category"] = "errors"
        elif event_type < 0.20:
            payload = random.choice(self.METRIC_PATTERNS).copy()
            payload.update(base)
            payload["category"] = "metrics"
        else:
            payload = random.choice(self.LOG_TEMPLATES).copy()
            payload.update(base)
            payload["category"] = "logs"

        return payload


traffic_simulator = ExternalTrafficSimulator()
