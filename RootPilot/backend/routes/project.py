"""
Project Upload API Routes
"""
import json
import zipfile
import os
import tempfile
from io import BytesIO
from pathlib import Path
from werkzeug.utils import secure_filename
from flask import Blueprint, jsonify, request
from services.project_analyzer import project_analyzer

project_bp = Blueprint("project", __name__, url_prefix="/api/project")

ALLOWED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".html",
    ".css",
    ".json",
    ".yaml",
    ".yml",
    ".md",
    ".txt",
    ".log",
    ".ini",
    ".cfg",
    ".zip"
}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB per file
MAX_TOTAL_UPLOAD_SIZE = 20 * 1024 * 1024  # 20MB total for folder uploads


def _is_text_file(content: bytes) -> bool:
    if not content:
        return True
    if b"\0" in content:
        return False
    sample = content[:512]
    try:
        sample.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def _analyze_file_content(filename: str, text: str, raw_bytes: bytes) -> dict:
    extension = Path(filename).suffix.lower()
    summary = {
        "filename": filename,
        "size_bytes": len(raw_bytes),
        "extension": extension,
        "line_count": text.count("\n") + 1,
        "warnings": [],
        "runnable": False,
        "work_status": "Review required",
        "recommendations": []
    }

    body_lower = text.lower()

    if "todo" in body_lower or "fixme" in body_lower:
        summary["warnings"].append("The file contains TODO or FIXME markers.")

    if extension == ".py":
        if "if __name__ == \"__main__\"" in text or "app.run(" in text:
            summary["runnable"] = True
            summary["work_status"] = "Likely runnable as a Python entrypoint"
        else:
            summary["recommendations"].append("Add a Python entrypoint or confirm the script is intended for import-only use.")

    elif extension in {".js", ".jsx", ".ts", ".tsx"}:
        if "export default" in text or "createRoot(" in text or "ReactDOM.render(" in text:
            summary["runnable"] = True
            summary["work_status"] = "Likely runnable as a JavaScript/TypeScript module"
        else:
            summary["recommendations"].append("Verify whether this file is part of a frontend build or a Node.js entrypoint.")

    elif extension == ".html":
        if "<html" in body_lower or "<!doctype html>" in body_lower:
            summary["runnable"] = True
            summary["work_status"] = "Valid HTML file detected"

    elif extension == ".json":
        try:
            json.loads(text)
            summary["runnable"] = True
            summary["work_status"] = "Valid JSON content"
        except json.JSONDecodeError:
            summary["warnings"].append("JSON syntax appears invalid.")
            summary["work_status"] = "Invalid JSON"

    elif extension in {".yaml", ".yml"}:
        if ":" in text:
            summary["runnable"] = True
            summary["work_status"] = "Likely valid YAML content"

    elif extension == ".zip":
        try:
            archive = zipfile.ZipFile(BytesIO(raw_bytes))
            file_list = archive.namelist()
            summary["archive_entries"] = file_list[:25]
            summary["archive_count"] = len(file_list)
            summary["runnable"] = True
            summary["work_status"] = "Zip archive uploaded successfully"
        except zipfile.BadZipFile:
            summary["warnings"].append("The uploaded ZIP archive is not valid.")
            summary["work_status"] = "Invalid ZIP archive"

    else:
        summary["recommendations"].append("This file type is accepted, but the upload feature only performs a static content review.")

    if not summary["warnings"] and not summary["recommendations"] and not summary["runnable"]:
        summary["work_status"] = "Review recommended before running"

    return summary


def _suggest_project_commands(file_summaries):
    commands = []
    names = [entry["filename"].lower() for entry in file_summaries]

    if any(name.endswith("package.json") for name in names):
        commands.extend([
            "npm install",
            "npm test",
            "npm run build"
        ])

    if any(name.endswith("requirements.txt") for name in names):
        commands.extend([
            "python -m pip install -r requirements.txt",
            "pytest"
        ])

    if any(name == "dockerfile" for name in names):
        commands.append("docker build -t project .")

    if not commands:
        commands.append("Review the project structure and run the framework-specific tests or build commands.")

    return commands


def _analyze_project_files(files):
    project_files = []
    total_size = 0
    warnings = []

    for file in files:
        original_name = file.filename or ""
        if not original_name:
            continue

        relative_name = original_name
        filename = Path(relative_name).name
        extension = Path(filename).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            return {
                "status": "error",
                "message": f"Unsupported file type in upload: {extension}.",
                "supported_types": sorted(ALLOWED_EXTENSIONS)
            }, 400

        raw_bytes = file.read(MAX_FILE_SIZE + 1)
        truncated = len(raw_bytes) > MAX_FILE_SIZE
        if truncated:
            raw_bytes = raw_bytes[:MAX_FILE_SIZE]

        if extension != ".zip" and not _is_text_file(raw_bytes):
            warnings.append(f"Binary file skipped during text review: {relative_name}")
            continue

        text = raw_bytes.decode("utf-8", errors="replace") if extension != ".zip" else ""
        summary = _analyze_file_content(relative_name, text, raw_bytes)
        summary["relative_path"] = relative_name
        summary["truncated"] = truncated
        project_files.append(summary)
        total_size += len(raw_bytes)

    if total_size > MAX_TOTAL_UPLOAD_SIZE:
        return {
            "status": "error",
            "message": "The uploaded project exceeds the total allowed size.",
            "max_total_size_bytes": MAX_TOTAL_UPLOAD_SIZE
        }, 400

    return {
        "project_file_count": len(project_files),
        "project_total_size_bytes": total_size,
        "runnable_files": [item["relative_path"] for item in project_files if item["runnable"]],
        "summary": f"Uploaded project contains {len(project_files)} analyzable file(s).",
        "recommendations": _suggest_project_commands(project_files),
        "warnings": warnings,
        "file_summaries": project_files[:100]
    }, 200


@project_bp.route("/upload", methods=["POST"])
def upload_project_file():
    """Upload a file or folder for project validation and basic analysis (fast)."""
    files = request.files.getlist("files") or []
    if not files:
        single_file = request.files.get("file")
        if single_file:
            files = [single_file]

    if not files:
        return jsonify({
            "status": "error",
            "message": "No file provided. Use the 'files' field to upload a project file or folder."
        }), 400

    if len(files) == 1 and Path(files[0].filename or "").suffix.lower() == ".zip":
        file = files[0]
        filename = secure_filename(file.filename or "")

        if not filename:
            return jsonify({
                "status": "error",
                "message": "Invalid file name."
            }), 400

        raw_bytes = file.read(MAX_FILE_SIZE + 1)
        truncated = len(raw_bytes) > MAX_FILE_SIZE
        if truncated:
            raw_bytes = raw_bytes[:MAX_FILE_SIZE]

        analysis = _analyze_file_content(filename, "", raw_bytes)
        analysis["truncated"] = truncated
        analysis["project_file_count"] = 1
        analysis["project_total_size_bytes"] = len(raw_bytes)
        analysis["recommendations"] = _suggest_project_commands([analysis])
        analysis["message"] = "Project archive uploaded and reviewed. This is a static analysis summary."

        return jsonify({
            "status": "success",
            "data": analysis
        }), 200

    analysis, status = _analyze_project_files(files)
    if status != 200:
        return jsonify(analysis), status

    analysis["message"] = "Project upload completed and reviewed. This is a static project analysis summary."
    return jsonify({
        "status": "success",
        "data": analysis
    }), 200


@project_bp.route("/analyze", methods=["POST"])
def analyze_project():
    """Upload and analyze a project for security, performance, and infrastructure issues."""
    files = request.files.getlist("files") or []
    if not files:
        single_file = request.files.get("file")
        if single_file:
            files = [single_file]

    if not files:
        return jsonify({
            "status": "error",
            "message": "No file provided."
        }), 400

    # Save uploaded files to temporary directory
    temp_dir = tempfile.mkdtemp()
    project_name = request.form.get("project_name", "uploaded_project")

    try:
        for file in files:
            if file.filename:
                filename = secure_filename(file.filename)
                if filename:  # Additional safety check
                    file_path = os.path.join(temp_dir, filename)
                    file.save(file_path)

        # Analyze the project with timeout protection
        analysis = project_analyzer.analyze_project(temp_dir, project_name)
        
        # Check if analysis had errors
        if "error" in analysis:
            return jsonify({
                "status": "error",
                "message": f"Analysis encountered an error: {analysis['error']}"
            }), 500

        return jsonify({
            "status": "success",
            "data": analysis
        }), 200
    except Exception as e:
        import traceback
        error_msg = str(e)
        return jsonify({
            "status": "error",
            "message": f"Analysis failed: {error_msg}",
            "error_detail": traceback.format_exc()
        }), 500
    finally:
        # Cleanup temp directory safely
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except Exception as cleanup_error:
            # Log but don't fail on cleanup errors
            pass


@project_bp.route("/github", methods=["POST"])
def analyze_github_repo():
    """Analyze a GitHub repository (simulated for demo)."""
    data = request.get_json() or {}
    repo_url = data.get("repo_url")

    if not repo_url:
        return jsonify({
            "status": "error",
            "message": "Repository URL is required"
        }), 400

    # Simulate GitHub analysis (in production, would clone and analyze)
    temp_dir = tempfile.mkdtemp()
    project_name = repo_url.split("/")[-1].replace(".git", "")

    try:
        # For demo, create a simulated project structure
        analysis = project_analyzer.analyze_project(temp_dir, project_name)

        return jsonify({
            "status": "success",
            "data": analysis
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"GitHub analysis failed: {str(e)}"
        }), 500
    finally:
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


@project_bp.route("/analysis/<analysis_id>", methods=["GET"])
def get_analysis(analysis_id):
    """Get analysis results by ID."""
    analysis = project_analyzer.get_analysis(analysis_id)

    if not analysis:
        return jsonify({
            "status": "error",
            "message": "Analysis not found"
        }), 404

    return jsonify({
        "status": "success",
        "data": analysis
    })


@project_bp.route("/incidents/<analysis_id>", methods=["GET"])
def get_project_incidents(analysis_id):
    """Get incidents for a specific analysis."""
    incidents = project_analyzer.get_incidents(analysis_id)

    return jsonify({
        "status": "success",
        "data": incidents,
        "count": len(incidents)
    })


@project_bp.route("/logs/<analysis_id>", methods=["GET"])
def get_project_logs(analysis_id):
    """Get logs for a specific analysis."""
    logs = project_analyzer.get_logs(analysis_id)

    return jsonify({
        "status": "success",
        "data": logs,
        "count": len(logs)
    })
