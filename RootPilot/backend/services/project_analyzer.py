
import os
import re
import zipfile
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError
import threading
import signal


class ProjectAnalyzer:

    FRAMEWORK_PATTERNS = {
        "Flask": [
            r"from flask import",
            r"Flask\("
        ],

        "Django": [
            r"from django",
            r"django-admin"
        ],

        "FastAPI": [
            r"from fastapi import",
            r"FastAPI\("
        ],

        "Node.js/Express": [
            r"require\(['\"]express['\"]",
            r"express\(\)"
        ],

        "Spring Boot": [
            r"@SpringBootApplication",
            r"org\.springframework"
        ]
    }

    SECURITY_PATTERNS = {
        "exposed_secret": {
            "patterns": [
                r"SECRET_KEY\s*=\s*['\"].+['\"]",
                r"API_KEY\s*=\s*['\"].+['\"]",
                r"PASSWORD\s*=\s*['\"].+['\"]"
            ],
            "severity": "CRITICAL",
            "title": "Hardcoded Secret Detected"
        },

        "debug_mode": {
            "patterns": [
                r"DEBUG\s*=\s*True",
                r"app\.debug\s*=\s*True"
            ],
            "severity": "HIGH",
            "title": "Debug Mode Enabled"
        },

        "unsafe_cors": {
            "patterns": [
                r"CORS\(app\)",
                r"Access-Control-Allow-Origin.*\*"
            ],
            "severity": "HIGH",
            "title": "Unsafe CORS Configuration"
        },

        "sql_injection": {
            "patterns": [
                r"execute\([^)]*f[\"']",
                r"execute\([^)]*\+"
            ],
            "severity": "CRITICAL",
            "title": "Possible SQL Injection"
        }
    }

    PERFORMANCE_PATTERNS = {
        "blocking_requests": {
            "patterns": [
                r"requests\.get\(",
                r"requests\.post\("
            ],
            "severity": "MEDIUM",
            "title": "Blocking HTTP Request"
        },

        "infinite_loop": {
            "patterns": [
                r"while True:"
            ],
            "severity": "HIGH",
            "title": "Infinite Loop Risk"
        },

        "sync_db_query": {
            "patterns": [
                r"\.execute\(",
                r"\.fetchall\("
            ],
            "severity": "MEDIUM",
            "title": "Blocking Database Query"
        }
    }

    DATABASE_PATTERNS = {
        "PostgreSQL": [
            r"postgresql://",
            r"psycopg2"
        ],

        "MySQL": [
            r"mysql://",
            r"pymysql"
        ],

        "MongoDB": [
            r"mongodb://",
            r"pymongo"
        ],

        "SQLite": [
            r"sqlite3",
            r"sqlite://"
        ]
    }

    def __init__(self):
        self.analysis_counter = 0
        self.analyses = {}
        self.analysis_timeout = 8  # 8 second timeout
        self._analysis_stop_event = threading.Event()

    def _run_with_timeout(self, func, *args, **kwargs):
        """Run a function with timeout protection"""
        def target():
            try:
                self._analysis_result = func(*args, **kwargs)
            except Exception as e:
                self._analysis_result = {"error": str(e)}

        thread = threading.Thread(target=target)
        thread.daemon = True
        self._analysis_result = None
        thread.start()
        thread.join(timeout=self.analysis_timeout)
        
        if thread.is_alive():
            self._analysis_stop_event.set()
            return {
                "error": "Analysis timeout - project too large or complex",
                "partial_result": True
            }
        
        return self._analysis_result

    # ======================================================
    # MAIN ANALYSIS
    # ======================================================

    def analyze_project(self, project_path: str, project_name: str = None):
        self._analysis_stop_event.clear()

        def _do_analysis():
            self.analysis_counter += 1
            analysis_id = f"ANA-{self.analysis_counter:05d}"

            try:
                # extract zip
                if project_path.endswith(".zip"):
                    project_path = self.extract_zip(project_path)

                # Scan with limit to prevent hanging on large projects
                files = self.scan_directory(project_path, max_files=100)
                
                if not files:
                    return {
                        "analysis_id": analysis_id,
                        "error": "No analyzable files found",
                        "total_files": 0,
                        "timestamp": datetime.now().isoformat()
                    }

                # Use ThreadPoolExecutor for parallel detection (2 workers instead of 4)
                with ThreadPoolExecutor(max_workers=2) as executor:
                    framework_future = executor.submit(self.detect_framework, files)
                    database_future = executor.submit(self.detect_database, files)
                    docker_future = executor.submit(self.detect_docker, files)
                    kubernetes_future = executor.submit(self.detect_kubernetes, files)

                    try:
                        framework = framework_future.result(timeout=3)
                        database = database_future.result(timeout=3)
                        docker = docker_future.result(timeout=2)
                        kubernetes = kubernetes_future.result(timeout=2)
                    except TimeoutError:
                        # Use defaults if timeout occurs
                        framework = "Not Detected"
                        database = "Not Detected"
                        docker = False
                        kubernetes = False

                # Run security/performance detection with limits
                security_issues = self.detect_security_issues(files[:50])  # Limit to 50 files
                performance_issues = self.detect_performance_issues(files[:50])  # Limit to 50 files

                incidents = self.generate_incidents(
                    security_issues[:3],  # Limit to 3 security issues
                    performance_issues[:2],  # Limit to 2 performance issues
                    framework,
                    database
                )

                ai_analysis = self.generate_ai_analysis(incidents)

                result = {
                    "analysis_id": analysis_id,
                    "framework": framework,
                    "database": database,
                    "docker": docker,
                    "kubernetes": kubernetes,
                    "total_files": len(files),
                    "incidents": incidents,
                    "security_issues": security_issues,
                    "performance_issues": performance_issues,
                    "ai_analysis": ai_analysis,
                    "timestamp": datetime.now().isoformat()
                }

                self.analyses[analysis_id] = result

                return result
            except Exception as e:
                return {
                    "analysis_id": analysis_id,
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }

        # Run analysis with timeout protection
        return self._run_with_timeout(_do_analysis)

    # ======================================================
    # ZIP EXTRACTION
    # ======================================================

    def extract_zip(self, zip_path):

        extract_folder = zip_path.replace(".zip", "_extracted")

        os.makedirs(extract_folder, exist_ok=True)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_folder)

        return extract_folder

    # ======================================================
    # DIRECTORY SCAN
    # ======================================================

    def scan_directory(self, project_path, max_files=100):
        """Scan directory with limits to prevent blocking on large projects"""
        files = []

        ignored = {
            ".git", "node_modules", "__pycache__", "venv", 
            ".venv", "dist", "build", ".next", "target", "vendor",
            "package-lock.json", "yarn.lock", ".env", "env"
        }

        allowed_extensions = (
            ".py", ".js", ".ts", ".jsx", ".tsx", ".json", ".yaml", ".yml"
        )
        
        max_chars_per_file = 5000  # Limit file size for analysis

        try:
            for root, dirs, filenames in os.walk(project_path):
                # Remove ignored directories to prevent traversal
                dirs[:] = [d for d in dirs if d not in ignored]
                
                # Early exit if we have enough files
                if len(files) >= max_files:
                    return files
                
                for file in filenames:
                    if file.endswith(allowed_extensions):
                        try:
                            file_path = os.path.join(root, file)
                            # Check file size before adding
                            try:
                                file_size = os.path.getsize(file_path)
                                if file_size > max_chars_per_file:
                                    continue  # Skip large files
                            except:
                                continue
                            
                            files.append(file_path)
                            if len(files) >= max_files:
                                return files
                        except Exception as e:
                            # Log but continue on individual file errors
                            continue
        except Exception as e:
            # Log the error but return what we've found so far
            pass
        
        return files

    # ======================================================
    # FRAMEWORK DETECTION
    # ======================================================

    def detect_framework(self, files):

        scores = {}

        for file_path in files[:30]:
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                for framework, patterns in self.FRAMEWORK_PATTERNS.items():
                    for pattern in patterns:
                        if re.search(pattern, content):
                            scores[framework] = scores.get(framework, 0) + 1

            except:
                continue

        if not scores:
            return "Unknown"

        return max(scores, key=scores.get)

    # ======================================================
    # DATABASE DETECTION
    # ======================================================

    def detect_database(self, files):

        for file_path in files[:30]:
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                for db, patterns in self.DATABASE_PATTERNS.items():
                    for pattern in patterns:
                        if re.search(pattern, content):
                            return db

            except:
                continue

        return "Not Detected"

    # ======================================================
    # DOCKER DETECTION
    # ======================================================

    def detect_docker(self, files):

        docker_files = [
            "Dockerfile",
            "docker-compose.yml",
            "docker-compose.yaml"
        ]

        for file_path in files:

            for docker_file in docker_files:

                if docker_file in file_path:
                    return True

        return False

    # ======================================================
    # KUBERNETES DETECTION
    # ======================================================

    def detect_kubernetes(self, files):

        patterns = [
            "deployment.yaml",
            "service.yaml",
            "k8s"
        ]

        for file_path in files:

            for pattern in patterns:

                if pattern in file_path.lower():
                    return True

        return False

    # ======================================================
    # SECURITY ANALYSIS
    # ======================================================

    def detect_security_issues(self, files):

        issues = []
        issues_lock = threading.Lock()
        MAX_ISSUES_PER_TYPE = 2

        def scan_file_security(file_path):
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()

                file_issues = []
                for line_number, line in enumerate(lines, start=1):
                    for issue_type, config in self.SECURITY_PATTERNS.items():
                        for pattern in config["patterns"]:
                            if re.search(pattern, line):
                                file_issues.append({
                                    "type": issue_type,
                                    "severity": config["severity"],
                                    "title": config["title"],
                                    "file": file_path,
                                    "line": line_number,
                                    "snippet": line.strip(),
                                    "reason": f"Matched pattern: {pattern}"
                                })
                                break
                    if len(file_issues) >= MAX_ISSUES_PER_TYPE:
                        break
                return file_issues
            except:
                return []

        # Process files in parallel
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(scan_file_security, f) for f in files[:50]]
            for future in as_completed(futures):
                file_issues = future.result()
                with issues_lock:
                    issues.extend(file_issues)
                    if len(issues) >= 5:
                        return issues[:5]

        return issues[:5]

    # ======================================================
    # PERFORMANCE ANALYSIS
    # ======================================================

    def detect_performance_issues(self, files):

        issues = []
        issues_lock = threading.Lock()
        MAX_ISSUES_PER_TYPE = 2

        def scan_file_performance(file_path):
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()

                file_issues = []
                for line_number, line in enumerate(lines, start=1):
                    for issue_type, config in self.PERFORMANCE_PATTERNS.items():
                        for pattern in config["patterns"]:
                            if re.search(pattern, line):
                                file_issues.append({
                                    "type": issue_type,
                                    "severity": config["severity"],
                                    "title": config["title"],
                                    "file": file_path,
                                    "line": line_number,
                                    "snippet": line.strip(),
                                    "reason": f"Matched pattern: {pattern}"
                                })
                                break
                    if len(file_issues) >= MAX_ISSUES_PER_TYPE:
                        break
                return file_issues
            except:
                return []

        # Process files in parallel
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(scan_file_performance, f) for f in files[:50]]
            for future in as_completed(futures):
                file_issues = future.result()
                with issues_lock:
                    issues.extend(file_issues)
                    if len(issues) >= 5:
                        return issues[:5]

        return issues[:5]

    # ======================================================
    # INCIDENT GENERATION
    # ======================================================

    def generate_incidents(
        self,
        security_issues,
        performance_issues,
        framework,
        database
    ):

        incidents = []

        # SECURITY INCIDENTS
        for issue in security_issues:

            incidents.append({
                "id": f"INC-{len(incidents)+1}",
                "severity": issue["severity"],
                "service": f"{framework.lower()}-service",

                "title": issue["title"],

                "description": (
                    f"{issue['title']} detected in "
                    f"{issue['file']}"
                ),

                "evidence": {
                    "file": issue["file"],
                    "line": issue["line"],
                    "snippet": issue["snippet"]
                },

                "timestamp": datetime.now().isoformat()
            })

        # PERFORMANCE INCIDENTS
        for issue in performance_issues:

            if len(incidents) >= 5:
                break

            incidents.append({
                "id": f"INC-{len(incidents)+1}",
                "severity": issue["severity"],
                "service": f"{framework.lower()}-api",

                "title": issue["title"],

                "description": (
                    f"{issue['title']} affecting performance"
                ),

                "evidence": {
                    "file": issue["file"],
                    "line": issue["line"],
                    "snippet": issue["snippet"]
                },

                "timestamp": datetime.now().isoformat()
            })

        # DATABASE INCIDENT
        if database != "Not Detected" and len(incidents) < 5:

            incidents.append({
                "id": f"INC-{len(incidents)+1}",
                "severity": "MEDIUM",
                "service": "database-service",

                "title": "Database Connection Risk",

                "description": (
                    f"{database} connections may require pooling"
                ),

                "evidence": {
                    "file": "database_config",
                    "line": 0,
                    "snippet": database
                },

                "timestamp": datetime.now().isoformat()
            })

        return incidents[:5]

    # ======================================================
    # AI ANALYSIS
    # ======================================================

    def generate_ai_analysis(self, incidents):

        if not incidents:

            return {
                "summary": "No critical incidents detected.",
                "confidence": 95,
                "recommendation": [
                    "Continue monitoring system health",
                    "Add automated tests",
                    "Enable production monitoring"
                ]
            }

        highest = incidents[0]

        analysis_map = {

            "Hardcoded Secret Detected":
                "Application secrets are hardcoded directly in source code. "
                "This creates major security risks if repository access is compromised.",

            "Possible SQL Injection":
                "Unsafe SQL query construction detected. "
                "Attackers may inject malicious SQL payloads.",

            "Blocking HTTP Request":
                "Synchronous HTTP requests may block workers "
                "and increase latency under traffic.",

            "Infinite Loop Risk":
                "Potential infinite loop detected which may "
                "cause CPU spikes and service instability.",

            "Debug Mode Enabled":
                "Production debug mode exposes stack traces "
                "and internal system information."
        }

        recommendations_map = {

            "Hardcoded Secret Detected": [
                "Move secrets into environment variables",
                "Use secret managers like Vault",
                "Rotate compromised credentials immediately"
            ],

            "Possible SQL Injection": [
                "Use parameterized queries",
                "Avoid string concatenation in SQL",
                "Add ORM validation"
            ],

            "Blocking HTTP Request": [
                "Use async HTTP libraries",
                "Add timeout handling",
                "Implement retry mechanisms"
            ],

            "Infinite Loop Risk": [
                "Add proper exit conditions",
                "Implement worker monitoring",
                "Limit retry attempts"
            ],

            "Debug Mode Enabled": [
                "Disable debug mode in production",
                "Use production WSGI servers",
                "Hide stack traces from users"
            ]
        }

        return {
            "root_cause":
                analysis_map.get(
                    highest["title"],
                    "Infrastructure anomaly detected."
                ),

            "confidence": 92,

            "affected_service": highest["service"],

            "technical_explanation":
                (
                    f"{highest['title']} detected from static analysis "
                    f"and correlated incident patterns."
                ),

            "recommended_fixes":
                recommendations_map.get(
                    highest["title"],
                    ["Review infrastructure configuration"]
                )
        }

     # ======================================================
    # GET ANALYSIS
    # ======================================================

    def get_analysis(self, analysis_id):

        return self.analyses.get(analysis_id)

    def get_incidents(self, analysis_id):
        """Get incidents for a specific analysis"""
        analysis = self.analyses.get(analysis_id)
        if analysis:
            return analysis.get("incidents", [])
        return []

    def get_logs(self, analysis_id):
        """Get logs for a specific analysis"""
        analysis = self.analyses.get(analysis_id)
        if analysis:
            return {
                "analysis_id": analysis_id,
                "security_issues": analysis.get("security_issues", []),
                "performance_issues": analysis.get("performance_issues", []),
                "framework": analysis.get("framework", "Unknown"),
                "database": analysis.get("database", "Not Detected"),
                "timestamp": analysis.get("timestamp")
            }
        return {}


# ==========================================================
# GLOBAL INSTANCE
# ==========================================================

project_analyzer = ProjectAnalyzer()