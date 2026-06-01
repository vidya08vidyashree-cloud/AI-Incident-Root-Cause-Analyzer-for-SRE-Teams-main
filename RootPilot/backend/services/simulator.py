"""
Incident Simulator - Generates realistic infrastructure incidents for testing
"""
import random
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any

class IncidentSimulator:
    """Simulates infrastructure incidents and anomalies"""
    
    INCIDENT_TYPES = [
        "database_timeout",
        "memory_leak",
        "api_failure",
        "deployment_issue",
        "authentication_failure",
        "pod_crash",
        "high_cpu_usage",
        "network_latency_spike",
        "service_unavailable",
        "cascading_failure"
    ]
    
    SERVICES = [
        "payment-api",
        "auth-service",
        "notification-service",
        "database-service",
        "analytics-service",
        "cache-service",
        "api-gateway",
        "user-service"
    ]
    
    SEVERITY_LEVELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    
    def __init__(self):
        self.active_incidents = []
        self.incident_counter = 0
        self.MAX_ACTIVE_INCIDENTS = 8

    def cleanup_active_incidents(self) -> None:
        active = [inc for inc in self.active_incidents if inc["status"] == "active"]
        if len(active) <= self.MAX_ACTIVE_INCIDENTS:
            return

        active.sort(key=lambda inc: (self._get_severity_rank(inc["severity"]), self._incident_age_seconds(inc)))
        while len(active) > self.MAX_ACTIVE_INCIDENTS:
            incident = active.pop(0)
            incident["status"] = "resolved"
            incident["resolution_time"] = datetime.now().isoformat()

    def enforce_active_incident_limit(self) -> None:
        """Force active incidents below the configured maximum."""
        active = [inc for inc in self.active_incidents if inc["status"] == "active"]
        if len(active) <= self.MAX_ACTIVE_INCIDENTS:
            return

        active.sort(key=lambda inc: (self._get_severity_rank(inc.get("severity", "LOW")), self._incident_age_seconds(inc)))
        while len(active) > self.MAX_ACTIVE_INCIDENTS:
            incident = active.pop(0)
            incident["status"] = "resolved"
            incident["resolution_time"] = datetime.now().isoformat()

    def generate_incident(self, incident_type: str = None) -> Dict[str, Any]:
        """Generate a realistic infrastructure incident"""
        
        if not incident_type:
            incident_type = random.choice(self.INCIDENT_TYPES)
        
        self.incident_counter += 1
        incident_id = f"INC-{self.incident_counter:05d}"
        
        # Generate incident details based on type
        incident_data = self._create_incident_by_type(incident_type, incident_id)
        
        self.active_incidents.append(incident_data)
        return incident_data
    
    def _create_incident_by_type(self, incident_type: str, incident_id: str) -> Dict[str, Any]:
        """Create incident details based on type"""
        
        affected_services = random.sample(self.SERVICES, random.randint(1, 2))
        service_name = affected_services[0]
        base_incident = {
            "id": incident_id,
            "type": incident_type,
            "timestamp": datetime.now().isoformat(),
            "affected_services": affected_services,
            "service": service_name,
            "detection_method": random.choice(["anomaly_detection", "threshold_breach", "log_analysis"]),
            "status": "active"
        }
        
        if incident_type == "database_timeout":
            base_incident.update({
                "severity": "HIGH",
                "title": "Database Connection Pool Exhaustion",
                "description": "Database connections are timing out",
                "metrics": {
                    "cpu": random.randint(75, 95),
                    "memory": random.randint(80, 95),
                    "latency": random.randint(800, 2000),
                    "error_rate": random.randint(15, 45),
                    "requests_per_minute": random.randint(5000, 8000)
                },
                "logs": [
                    "ERROR: Connection pool exhausted at 10:45:32",
                    "ERROR: Unable to acquire database connection",
                    "WARN: Retry attempt 3 of 5",
                    "ERROR: Query timeout after 30s",
                    "ERROR: Cascading failures detected"
                ]
            })
        elif incident_type == "memory_leak":
            base_incident.update({
                "severity": "CRITICAL",
                "title": "Memory Leak Detected",
                "description": "Service memory usage continuously increasing",
                "metrics": {
                    "cpu": random.randint(60, 80),
                    "memory": random.randint(88, 98),
                    "latency": random.randint(300, 600),
                    "error_rate": random.randint(5, 20),
                    "requests_per_minute": random.randint(3000, 5000)
                },
                "logs": [
                    "WARN: Memory usage 78% at 10:40:00",
                    "WARN: Memory usage 85% at 10:42:00",
                    "WARN: Memory usage 92% at 10:44:00",
                    "ERROR: OOM killer invoked",
                    "ERROR: Service restart initiated"
                ]
            })
        elif incident_type == "api_failure":
            base_incident.update({
                "severity": "HIGH",
                "title": "API Service Failure",
                "description": "Multiple API endpoints returning 500 errors",
                "metrics": {
                    "cpu": random.randint(70, 90),
                    "memory": random.randint(60, 80),
                    "latency": random.randint(2000, 5000),
                    "error_rate": random.randint(40, 80),
                    "requests_per_minute": random.randint(2000, 4000)
                },
                "logs": [
                    "ERROR: 500 Internal Server Error",
                    "ERROR: Unhandled exception in request handler",
                    "ERROR: Service unavailable - circuit breaker open",
                    "WARN: Attempting automatic recovery",
                    "INFO: Service recovery in progress"
                ]
            })
        elif incident_type == "high_cpu_usage":
            base_incident.update({
                "severity": "MEDIUM",
                "title": "CPU Usage Spike",
                "description": "CPU utilization exceeds 90%",
                "metrics": {
                    "cpu": random.randint(92, 99),
                    "memory": random.randint(40, 60),
                    "latency": random.randint(500, 1500),
                    "error_rate": random.randint(5, 15),
                    "requests_per_minute": random.randint(8000, 12000)
                },
                "logs": [
                    "WARN: CPU usage at 88%",
                    "WARN: CPU usage at 95%",
                    "WARN: Request queue depth increasing",
                    "INFO: Scaling service replicas",
                    "INFO: Load balancer distributing traffic"
                ]
            })
        elif incident_type == "network_latency_spike":
            base_incident.update({
                "severity": "MEDIUM",
                "title": "Network Latency Spike",
                "description": "Network latency significantly increased",
                "metrics": {
                    "cpu": random.randint(50, 70),
                    "memory": random.randint(50, 70),
                    "latency": random.randint(1500, 4000),
                    "error_rate": random.randint(10, 25),
                    "requests_per_minute": random.randint(4000, 6000)
                },
                "logs": [
                    "WARN: Network latency 150ms",
                    "WARN: Network latency 450ms",
                    "WARN: Packet loss detected",
                    "INFO: Investigating network stack",
                    "INFO: Network issue resolved"
                ]
            })
        else:
            base_incident.update({
                "severity": random.choice(self.SEVERITY_LEVELS),
                "title": f"Incident: {incident_type.replace('_', ' ').title()}",
                "description": "An infrastructure incident has been detected",
                "metrics": {
                    "cpu": random.randint(50, 95),
                    "memory": random.randint(50, 95),
                    "latency": random.randint(100, 3000),
                    "error_rate": random.randint(5, 50),
                    "requests_per_minute": random.randint(1000, 10000)
                },
                "logs": ["ERROR: Incident detected", "Analyzing logs...", "Metrics collected"]
            })
        
        return base_incident
    
    def resolve_incident(self, incident_id: str) -> Dict[str, Any]:
        """Resolve an active incident"""
        for incident in self.active_incidents:
            if incident["id"] == incident_id:
                incident["status"] = "resolved"
                incident["resolution_time"] = datetime.now().isoformat()
                return incident
        return None
    
    def get_active_incidents(self) -> List[Dict[str, Any]]:
        """Get all active incidents"""
        self.enforce_active_incident_limit()
        self.cleanup_active_incidents()
        return [inc for inc in self.active_incidents if inc["status"] == "active"]
    
    def get_all_incidents(self) -> List[Dict[str, Any]]:
        """Get all incidents"""
        return self.active_incidents

    def _get_severity_rank(self, severity: str) -> int:
        ranking = {
            "LOW": 1,
            "MEDIUM": 2,
            "HIGH": 3,
            "CRITICAL": 4
        }
        return ranking.get(severity.upper(), 0)

    def _incident_age_seconds(self, incident: Dict[str, Any]) -> float:
        try:
            timestamp = datetime.fromisoformat(incident["timestamp"])
            return (datetime.now() - timestamp).total_seconds()
        except Exception:
            return 0.0

    def maybe_resolve_incident(self) -> None:
        """Resolve stale or low-priority active incidents to keep counts realistic."""
        active = self.get_active_incidents()
        if not active:
            return

        while len(active) > self.MAX_ACTIVE_INCIDENTS:
            candidates = sorted(
                active,
                key=lambda inc: (
                    self._get_severity_rank(inc["severity"]),
                    -self._incident_age_seconds(inc)
                )
            )
            incident = candidates[0]
            incident["status"] = "resolved"
            incident["resolution_time"] = datetime.now().isoformat()
            active = self.get_active_incidents()

        stale_candidates = [inc for inc in active if self._incident_age_seconds(inc) > 180]
        for incident in stale_candidates:
            if len(active) <= self.MAX_ACTIVE_INCIDENTS:
                break
            incident["status"] = "resolved"
            incident["resolution_time"] = datetime.now().isoformat()
            active = self.get_active_incidents()

    def _higher_severity(self, current: str, candidate: str) -> str:
        return current if self._get_severity_rank(current) >= self._get_severity_rank(candidate) else candidate

    def get_active_incident_groups(self) -> List[Dict[str, Any]]:
        """Group active incidents by type and service to reduce noise."""
        self.enforce_active_incident_limit()
        self.maybe_resolve_incident()
        active = self.get_active_incidents()
        groups: Dict[str, Dict[str, Any]] = {}

        for incident in active:
            key = f"{incident['type']}|{','.join(sorted(incident.get('affected_services', [])))}"

            if key not in groups:
                groups[key] = {
                    "id": f"GROUP-{len(groups) + 1:03d}",
                    "type": incident["type"],
                    "title": incident["title"],
                    "description": incident["description"],
                    "severity": incident["severity"],
                    "affected_services": list(dict.fromkeys(incident.get("affected_services", []))),
                    "incident_ids": [incident["id"]],
                    "count": 1,
                    "timestamp": incident["timestamp"],
                    "detection_method": "correlation_engine",
                    "metrics": incident.get("metrics", {}),
                    "logs": incident.get("logs", [])[:3],
                    "source": incident.get("source", "simulator")
                }
            else:
                group = groups[key]
                group["count"] += 1
                group["incident_ids"].append(incident["id"])
                group["severity"] = self._higher_severity(group["severity"], incident["severity"])
                group["affected_services"] = sorted(list({*group["affected_services"], *incident.get("affected_services", [])}))
                group["logs"].extend(incident.get("logs", [])[:2])

        grouped = []
        for group in groups.values():
            if group["count"] > 1:
                group["description"] = f"Correlated {group['count']} related incidents into one consolidated issue."
            grouped.append(group)

        return sorted(
            grouped,
            key=lambda entry: (
                -self._get_severity_rank(entry["severity"]),
                -entry["count"],
                entry["title"]
            )
        )

    def create_incident_from_external(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an active incident from an external monitoring event."""
        self.incident_counter += 1
        incident_id = f"INC-{self.incident_counter:05d}"

        service_name = event_data.get("service") or "external-service"
        incident = {
            "id": incident_id,
            "type": event_data.get("issue_type", "api_failure"),
            "timestamp": event_data.get("timestamp", datetime.now().isoformat()),
            "affected_services": [service_name],
            "service": service_name,
            "detection_method": "external_event",
            "status": "active",
            "title": event_data.get("message", "External issue detected"),
            "description": event_data.get("message", ""),
            "severity": event_data.get("severity", "HIGH"),
            "metrics": {
                "cpu": event_data.get("cpu", random.randint(35, 90)),
                "memory": event_data.get("memory", random.randint(40, 90)),
                "latency": event_data.get("latency", 1200),
                "error_rate": 10.0,
                "requests_per_minute": event_data.get("requests_per_minute", random.randint(2000, 7000))
            },
            "logs": [event_data.get("message", "External event")],
            "stack_trace": event_data.get("stack_trace"),
            "source": event_data.get("source", "external")
        }

        self.active_incidents.append(incident)
        return incident


# Global instance
simulator = IncidentSimulator()
