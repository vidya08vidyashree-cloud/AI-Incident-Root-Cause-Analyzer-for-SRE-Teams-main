"""
Alert Engine - Generates and manages alert notifications
"""
from datetime import datetime
from typing import Dict, List, Any

class AlertEngine:
    """Manages alert generation and delivery"""
    
    ALERT_TEMPLATES = {
        "critical": {
            "icon": "🔴",
            "color": "#FF3333",
            "sound": True,
            "priority": "CRITICAL"
        },
        "high": {
            "icon": "🟠",
            "color": "#FF9900",
            "sound": True,
            "priority": "HIGH"
        },
        "medium": {
            "icon": "🟡",
            "color": "#FFCC00",
            "sound": False,
            "priority": "MEDIUM"
        },
        "low": {
            "icon": "🟢",
            "color": "#00CC00",
            "sound": False,
            "priority": "LOW"
        }
    }
    
    def __init__(self):
        self.alerts = []
        self.alert_counter = 0
    
    def create_alert(
        self,
        title: str,
        description: str,
        severity: str,
        service: str,
        incident_id: str = None
    ) -> Dict[str, Any]:
        """Create a new alert"""
        
        self.alert_counter += 1
        alert_id = f"ALERT-{self.alert_counter:05d}"
        
        template = self.ALERT_TEMPLATES.get(severity.lower(), self.ALERT_TEMPLATES["medium"])
        
        normalized_title = title.strip()
        normalized_service = service.strip() if service else "system"
        normalized_severity = severity.upper()

        existing = next(
            (
                a for a in self.alerts
                if not a["acknowledged"]
                and a["title"] == normalized_title
                and a["service"] == normalized_service
                and a["severity"] == normalized_severity
                and a["incident_id"] == incident_id
            ),
            None
        )

        if existing:
            existing["timestamp"] = datetime.now().isoformat()
            existing["description"] = description
            return existing

        alert = {
            "id": alert_id,
            "title": normalized_title,
            "description": description,
            "severity": normalized_severity,
            "service": normalized_service,
            "incident_id": incident_id,
            "timestamp": datetime.now().isoformat(),
            "icon": template["icon"],
            "color": template["color"],
            "sound": template["sound"],
            "priority": template["priority"],
            "read": False,
            "acknowledged": False
        }
        
        self.alerts.append(alert)
        return alert
    
    def acknowledge_alert(self, alert_id: str) -> Dict[str, Any]:
        """Acknowledge an alert"""
        for alert in self.alerts:
            if alert["id"] == alert_id:
                alert["acknowledged"] = True
                alert["acknowledged_at"] = datetime.now().isoformat()
                return alert
        return None
    
    def mark_as_read(self, alert_id: str) -> Dict[str, Any]:
        """Mark alert as read"""
        for alert in self.alerts:
            if alert["id"] == alert_id:
                alert["read"] = True
                return alert
        return None
    
    def get_active_alerts(self, severity: str = None) -> List[Dict[str, Any]]:
        """Get active unacknowledged alerts"""
        alerts = [a for a in self.alerts if not a["acknowledged"]]
        
        if severity:
            alerts = [a for a in alerts if a["severity"] == severity.upper()]
        
        return sorted(alerts, key=lambda x: x["timestamp"], reverse=True)
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most recent alerts"""
        return sorted(self.alerts, key=lambda x: x["timestamp"], reverse=True)[:limit]
    
    def get_correlated_alerts(self) -> List[Dict[str, Any]]:
        """Group similar active alerts to reduce noise."""
        active = self.get_active_alerts()
        grouped: Dict[str, Dict[str, Any]] = {}

        for alert in active:
            key = f"{alert['title'].lower()}|{alert['service']}|{alert['severity']}"
            if key not in grouped:
                grouped[key] = {
                    "id": f"ALERT-GROUP-{len(grouped) + 1:03d}",
                    "title": alert["title"],
                    "description": alert["description"],
                    "severity": alert["severity"],
                    "service": alert["service"],
                    "count": 1,
                    "alert_ids": [alert["id"]],
                    "timestamp": alert["timestamp"],
                    "icon": alert["icon"],
                    "color": alert["color"]
                }
            else:
                grouped[key]["count"] += 1
                grouped[key]["alert_ids"].append(alert["id"])

        return sorted(
            grouped.values(),
            key=lambda entry: (entry["severity"] != "CRITICAL", entry["severity"] != "HIGH", -entry["count"], entry["title"])
        )
    
    def clear_old_alerts(self, hours: int = 24) -> int:
        """Clear alerts older than specified hours"""
        # Implementation for clearing old alerts
        return 0
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Get alert summary statistics"""
        groups = self.get_correlated_alerts()
        active = self.get_active_alerts()
        summary = {
            "total_alerts": len(self.alerts),
            "active_alerts": len(groups),
            "correlated_alerts": len(groups),
            "critical": len([g for g in groups if g["severity"] == "CRITICAL"]),
            "high": len([g for g in groups if g["severity"] == "HIGH"]),
            "medium": len([g for g in groups if g["severity"] == "MEDIUM"]),
            "low": len([g for g in groups if g["severity"] == "LOW"]),
            "unread": len([
                g for g in groups
                if any(not (self._get_alert_by_id(alert_id) or {}).get("read", True) for alert_id in g["alert_ids"])
            ]) if groups else 0,
            "acknowledged": len([a for a in self.alerts if a["acknowledged"]])
        }
        
        return summary

    def _get_alert_by_id(self, alert_id: str) -> Dict[str, Any]:
        """Find a specific alert by ID"""
        return next((a for a in self.alerts if a["id"] == alert_id), None)


# Global instance
alert_engine = AlertEngine()
