"""
Incident Detector - Analyzes metrics and logs to detect anomalies
"""
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple

class AnomalyDetector:
    """Detects infrastructure anomalies using threshold-based logic"""
    
    # Thresholds for anomaly detection
    THRESHOLDS = {
        "cpu": {"warning": 70, "critical": 85},
        "memory": {"warning": 75, "critical": 90},
        "latency": {"warning": 500, "critical": 1500},
        "error_rate": {"warning": 5, "critical": 10},
        "requests_per_minute": {"warning": 10000, "critical": 15000}
    }
    
    def __init__(self):
        self.anomaly_history = []
        self.baseline_metrics = {
            "cpu": 30,
            "memory": 40,
            "latency": 150,
            "error_rate": 0.5,
            "requests_per_minute": 5000
        }
    
    def detect_anomalies(self, metrics: Dict[str, float]) -> Tuple[bool, List[str], str]:
        """
        Detect anomalies in metrics
        Returns: (anomaly_detected, anomaly_list, overall_severity)
        """
        anomalies = []
        severity = "NORMAL"
        
        for metric, value in metrics.items():
            if metric not in self.THRESHOLDS:
                continue
            
            thresholds = self.THRESHOLDS[metric]
            
            if value >= thresholds["critical"]:
                anomalies.append(f"{metric} CRITICAL: {value}")
                severity = "CRITICAL"
            elif value >= thresholds["warning"]:
                anomalies.append(f"{metric} WARNING: {value}")
                if severity != "CRITICAL":
                    severity = "HIGH"
        
        return len(anomalies) > 0, anomalies, severity
    
    def analyze_logs(self, logs: List[str]) -> Dict[str, Any]:
        """Analyze logs for error patterns"""
        analysis = {
            "error_count": 0,
            "warning_count": 0,
            "error_types": [],
            "recent_errors": []
        }
        
        for log in logs:
            if "ERROR" in log:
                analysis["error_count"] += 1
                analysis["recent_errors"].append(log)
                low = log.lower()

                if "connection pool exhausted" in low:
                    analysis["error_types"].append("pool_exhausted")
                elif "timeout" in low:
                    analysis["error_types"].append("timeout")
                elif "connection" in low:
                    analysis["error_types"].append("connection_error")
                elif "oom" in low or "out of memory" in low:
                    analysis["error_types"].append("out_of_memory")
                elif "circuit breaker" in low:
                    analysis["error_types"].append("circuit_breaker")

            if "WARN" in log:
                analysis["warning_count"] += 1
        
        return analysis
    
    def calculate_anomaly_score(self, metrics: Dict[str, float]) -> float:
        """Calculate overall anomaly score (0-100)"""
        total_score = 0
        count = 0
        
        for metric, value in metrics.items():
            if metric not in self.THRESHOLDS:
                continue
            
            baseline = self.baseline_metrics.get(metric, 0)
            if baseline == 0:
                continue
            
            # Calculate deviation from baseline
            deviation = ((value - baseline) / baseline) * 100
            deviation = max(0, min(100, deviation))  # Clamp 0-100
            
            total_score += deviation
            count += 1
        
        return total_score / count if count > 0 else 0
    
    def get_anomaly_history(self) -> List[Dict[str, Any]]:
        """Get history of detected anomalies"""
        return self.anomaly_history
    
    def record_anomaly(self, anomaly_data: Dict[str, Any]) -> None:
        """Record an anomaly event"""
        anomaly_data["timestamp"] = datetime.now().isoformat()
        self.anomaly_history.append(anomaly_data)


class MetricsGenerator:
    """Generate realistic infrastructure metrics"""
    
    def __init__(self):
        self.trend = {
            "cpu": 0,
            "memory": 0,
            "latency": 0,
            "error_rate": 0,
            "requests_per_minute": 0
        }
    
    def generate_metrics(self, incident_active: bool = False) -> Dict[str, float]:
        """Generate realistic metrics with optional incident spike"""
        if incident_active:
            # Generate spiked metrics during incident
            return {
                "cpu": random.randint(75, 98),
                "memory": random.randint(70, 95),
                "latency": random.randint(500, 3000),
                "error_rate": random.randint(5, 45),
                "requests_per_minute": random.randint(3000, 10000)
            }
        else:
            # Generate normal metrics
            return {
                "cpu": random.randint(20, 50),
                "memory": random.randint(30, 60),
                "latency": random.randint(50, 300),
                "error_rate": random.randint(0, 2),
                "requests_per_minute": random.randint(2000, 5000)
            }


# Global instances
detector = AnomalyDetector()
metrics_generator = MetricsGenerator()
