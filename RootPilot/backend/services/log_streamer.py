"""
Real-time log streamer simulator.
Generates realistic service logs, correlates incidents, and provides summary/trend data.
"""
from collections import Counter
from datetime import datetime, timedelta
import random

SERVICES = [
    "payment-api",
    "auth-service",
    "checkout-service",
    "inventory-service",
    "analytics-service"
]

LOG_TEMPLATES = [
    {
        "level": "INFO",
        "message": "Health check passed",
        "error_type": None
    },
    {
        "level": "INFO",
        "message": "Cache warmed successfully",
        "error_type": None
    },
    {
        "level": "WARNING",
        "message": "Latency increased to {latency}ms",
        "error_type": "latency_spike"
    },
    {
        "level": "WARNING",
        "message": "Slow disk response detected on {service}",
        "error_type": "disk_slow"
    },
    {
        "level": "ERROR",
        "message": "JWT token validation failed",
        "error_type": "auth_failure"
    },
    {
        "level": "ERROR",
        "message": "Database connection timeout after {milliseconds}ms",
        "error_type": "timeout"
    },
    {
        "level": "ERROR",
        "message": "Failed to write record to Redis cache",
        "error_type": "cache_write_failure"
    },
    {
        "level": "CRITICAL",
        "message": "Redis cache unavailable",
        "error_type": "cache_unavailable"
    },
    {
        "level": "CRITICAL",
        "message": "Circuit breaker opened for downstream service",
        "error_type": "circuit_breaker"
    },
    {
        "level": "ERROR",
        "message": "Service unavailable: downstream API returned 503",
        "error_type": "service_unavailable"
    },
    {
        "level": "WARNING",
        "message": "Request queue depth is rising",
        "error_type": "queue_pressure"
    }
]

HIGHLIGHT_MESSAGES = [
    "Retrying failed request to database",
    "Autoscaler detected a service health dip",
    "New deployment rolling out to checkout-service",
    "Infra heartbeat received from analytics cluster",
    "Connection pool usage at 82%"
]

INCIDENT_TEMPLATES = {
    "timeout": "Database timeout spike",
    "auth_failure": "Authentication failure burst",
    "cache_unavailable": "Redis cache outage",
    "circuit_breaker": "Circuit breaker event",
    "service_unavailable": "Downstream service outage",
    "latency_spike": "Latency spike detected",
    "disk_slow": "Slow disk I/O",
    "cache_write_failure": "Cache write failure",
    "queue_pressure": "Request queue pressure"
}

class LiveLogStreamer:
    def __init__(self):
        self.logs = []
        self.incidents = {}
        self.last_generated = datetime.now() - timedelta(seconds=5)
        self._seed_initial_logs()

    def _seed_initial_logs(self):
        for _ in range(20):
            self._append_log()

    def _current_timestamp(self):
        return datetime.now().isoformat()

    def _select_service(self):
        return random.choice(SERVICES)

    def _pick_template(self):
        weights = [4, 2, 12, 8, 8, 10, 6, 3, 2, 8, 6]
        return random.choices(LOG_TEMPLATES, weights=weights, k=1)[0]

    def _build_message(self, template, service):
        message = template["message"]
        return message.format(
            service=service,
            latency=random.randint(280, 1200),
            milliseconds=random.randint(450, 2200)
        )

    def _append_log(self):
        service = self._select_service()
        template = self._pick_template()
        message = self._build_message(template, service)
        log = {
            "timestamp": self._current_timestamp(),
            "service": service,
            "level": template["level"],
            "message": message,
            "error_type": template["error_type"],
            "trace_id": f"trace-{random.randint(100000, 999999)}"
        }
        self.logs.append(log)
        if len(self.logs) > 500:
            self.logs = self.logs[-500:]
        self._correlate_incident(log)

    def _correlate_incident(self, log):
        if log["level"] not in {"ERROR", "CRITICAL", "WARNING"}:
            return

        key = (log["service"], log["error_type"] or "general")
        incident = self.incidents.get(key)
        now = datetime.now()

        if incident and now - incident["last_seen"] < timedelta(minutes=10):
            incident["count"] += 1
            incident["last_seen"] = now
            incident["last_message"] = log["message"]
            incident["severity"] = log["level"]
        else:
            title = INCIDENT_TEMPLATES.get(log["error_type"], "Infrastructure incident")
            self.incidents[key] = {
                "id": f"incident-{random.randint(1000, 9999)}",
                "title": title,
                "service": log["service"],
                "severity": log["level"],
                "count": 1,
                "last_seen": now,
                "last_message": log["message"],
                "first_seen": now,
                "error_type": log["error_type"] or "general"
            }

        self._cleanup_incidents()

    def _cleanup_incidents(self):
        stale = []
        now = datetime.now()
        for key, incident in self.incidents.items():
            if now - incident["last_seen"] > timedelta(minutes=15):
                stale.append(key)
        for key in stale:
            del self.incidents[key]

        while len(self.incidents) > 12:
            oldest = min(self.incidents.items(), key=lambda item: item[1]["last_seen"])[0]
            del self.incidents[oldest]

    def _refresh(self):
        now = datetime.now()
        delta_seconds = max(1, int((now - self.last_generated).total_seconds()))
        self.last_generated = now
        buckets = min(8, max(1, delta_seconds // 2))
        for _ in range(buckets):
            self._append_log()

    def get_recent_logs(self, limit=50):
        self._refresh()
        return list(reversed(self.logs[-limit:]))

    def get_summary(self):
        self._refresh()
        recent = self.logs[-60:]
        active_services = len({entry["service"] for entry in recent})
        critical_errors = sum(1 for entry in recent if entry["level"] == "CRITICAL")
        logs_per_min = max(12, min(72, len(recent)))
        correlated_incidents = len(self.incidents)

        return {
            "logs_per_min": logs_per_min,
            "active_services": active_services,
            "critical_errors": critical_errors,
            "ai_correlated_incidents": correlated_incidents,
            "top_services": self._top_services(recent),
            "timestamp": self._current_timestamp()
        }

    def get_errors(self, limit=30):
        self._refresh()
        error_logs = [entry for entry in reversed(self.logs) if entry["level"] in {"ERROR", "CRITICAL", "WARNING"}]
        return error_logs[:limit]

    def get_trends(self):
        self._refresh()
        last_90 = self.logs[-90:]
        error_types = [entry["error_type"] for entry in last_90 if entry["error_type"]]
        error_counts = Counter(error_types)
        top_errors = [key for key, _ in error_counts.most_common(3)]
        total_errors = sum(1 for entry in last_90 if entry["level"] in {"ERROR", "CRITICAL"})
        previous_period = self.logs[-180:-90]
        previous_errors = sum(1 for entry in previous_period if entry["level"] in {"ERROR", "CRITICAL"})
        trend = "increasing" if total_errors >= previous_errors else "stable"
        confidence = random.randint(88, 96)

        top_error_label = top_errors[0].replace("_", " ") if top_errors else "No dominant error"
        likely_root = self._build_root_cause(top_error_label)
        recommended_fix = self._build_recommendation(top_error_label)

        return {
            "most_common_error": top_error_label,
            "error_trend": trend,
            "likely_root_cause": likely_root,
            "confidence": f"{confidence}%",
            "recommended_fix": recommended_fix,
            "top_errors": top_errors,
            "total_errors": total_errors
        }

    def _top_services(self, recent):
        counts = Counter(entry["service"] for entry in recent)
        return [{"service": service, "count": count} for service, count in counts.most_common(5)]

    def _build_root_cause(self, error_label):
        if "timeout" in error_label.lower():
            return "PostgreSQL connection pool exhaustion detected in checkout-service."
        if "auth" in error_label.lower():
            return "JWT validation errors are originating from auth-service under elevated login traffic."
        if "cache" in error_label.lower():
            return "Redis cache cluster is losing connectivity for inventory-service."
        if "circuit breaker" in error_label.lower():
            return "Downstream dependency instability is triggering circuit breaker behavior."
        return "Service-level instability detected across the infrastructure stack."

    def _build_recommendation(self, error_label):
        if "timeout" in error_label.lower():
            return "Increase DB pool size and optimize long-running queries."
        if "auth" in error_label.lower():
            return "Harden token validation and review recent auth service configuration changes."
        if "cache" in error_label.lower():
            return "Inspect Redis cluster health and failover settings."
        if "circuit breaker" in error_label.lower():
            return "Tune circuit breaker thresholds and validate downstream service capacity."
        return "Review the most frequent error sources and apply targeted fixes."


log_streamer = LiveLogStreamer()
