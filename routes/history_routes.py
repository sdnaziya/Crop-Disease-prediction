"""
LeafTrack-SG – History & Disease Library API Routes
"""
import os
import json
from flask import Blueprint, jsonify, send_file, abort, request

from database.db import get_history, get_stats, get_disease_library
import config

history_bp = Blueprint("history", __name__)


@history_bp.route("/api/history", methods=["GET"])
def prediction_history():
    """GET /api/history  – Returns recent prediction history."""
    limit = request.args.get("limit", 50, type=int)
    try:
        rows = get_history(limit=limit)
        return jsonify({"success": True, "history": rows}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@history_bp.route("/api/stats", methods=["GET"])
def dashboard_stats():
    """GET /api/stats  – Returns aggregate statistics for the dashboard."""
    try:
        stats = get_stats()
        return jsonify({"success": True, **stats}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@history_bp.route("/api/diseases", methods=["GET"])
def disease_library():
    """GET /api/diseases  – Returns all disease library entries."""
    try:
        diseases = get_disease_library()
        return jsonify({"success": True, "diseases": diseases}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@history_bp.route("/api/report/<int:pred_id>", methods=["GET"])
def download_report(pred_id: int):
    """GET /api/report/<id>  – Download a previously generated PDF report."""
    report_path = os.path.join(config.REPORTS_DIR, f"report_{pred_id}.pdf")
    if not os.path.exists(report_path):
        abort(404, description=f"Report {pred_id} not found.")
    return send_file(report_path, as_attachment=True,
                     download_name=f"LeafTrack_Report_{pred_id}.pdf",
                     mimetype="application/pdf")


@history_bp.route("/api/generate_report", methods=["POST"])
def generate_report():
    """
    POST /api/generate_report
    JSON body: { prediction_data: {...} }
    Generates and returns a PDF report.
    """
    data = request.get_json()
    if not data or "prediction_data" not in data:
        return jsonify({"success": False, "error": "No prediction data provided."}), 400

    pred_data = data["prediction_data"]

    try:
        from services.report_generator import generate_pdf_report
        import uuid
        report_id   = uuid.uuid4().hex[:12]
        report_path = os.path.join(config.REPORTS_DIR, f"report_{report_id}.pdf")
        generate_pdf_report(pred_data, report_path)

        return send_file(
            report_path,
            as_attachment=True,
            download_name=f"LeafTrack_Diagnosis_Report.pdf",
            mimetype="application/pdf",
        )
    except Exception as e:
        return jsonify({"success": False, "error": f"Report generation failed: {e}"}), 500


@history_bp.route("/api/generate_full_report", methods=["POST"])
def generate_full_report():
    """
    POST /api/generate_full_report
    JSON body: {
        prediction_data: {...},   ← AI prediction results from /api/predict
        form_data: {              ← Multi-step form data
            farm_location, farmer_name, email, language,
            crop_name, planting_date, farm_size, growth_stage,
            fungicide_used, fungicide_product,
            symptoms: [...], additional_description
        }
    }
    Generates a professional PDF report combining AI results + form data.
    """
    data = request.get_json()
    if not data or "prediction_data" not in data:
        return jsonify({"success": False, "error": "No prediction data provided."}), 400

    pred_data = data["prediction_data"]
    form_data = data.get("form_data", {})

    try:
        from services.report_generator import generate_full_pdf_report
        import uuid
        report_id   = uuid.uuid4().hex[:12]
        report_path = os.path.join(config.REPORTS_DIR, f"report_{report_id}.pdf")
        generate_full_pdf_report(pred_data, form_data, report_path)

        return send_file(
            report_path,
            as_attachment=True,
            download_name=f"LeafTrack_Crop_Disease_Report.pdf",
            mimetype="application/pdf",
        )
    except Exception as e:
        return jsonify({"success": False, "error": f"Report generation failed: {e}"}), 500
