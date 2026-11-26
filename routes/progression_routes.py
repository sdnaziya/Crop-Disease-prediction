"""
LeafTrack-SG – Disease Progression Monitoring Routes
Provides API endpoints for creating/reading monitoring sessions and
computing trend analysis from real stored prediction data.
"""
import uuid
from flask import Blueprint, request, jsonify, session

from database.db import (
    create_monitoring_session,
    link_prediction_to_session,
    get_all_sessions,
    get_session_predictions,
    get_session_by_id,
)
from services.progression import analyse_progression

progression_bp = Blueprint("progression", __name__)


@progression_bp.route("/api/sessions", methods=["GET"])
def list_sessions():
    """GET /api/sessions — Return all monitoring sessions."""
    try:
        sessions = get_all_sessions()
        return jsonify({"success": True, "sessions": sessions}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@progression_bp.route("/api/sessions", methods=["POST"])
def create_session():
    """
    POST /api/sessions — requires login.
    """
    if not session.get("user_id"):
        return jsonify({
            "success": False,
            "error": "Sign in required to create a monitoring session.",
            "login_required": True,
        }), 401

    data = request.get_json()
    if not data or not data.get("plant_label") or not data.get("crop_name"):
        return jsonify({
            "success": False,
            "error": "plant_label and crop_name are required."
        }), 400

    session_id = uuid.uuid4().hex[:16]
    try:
        create_monitoring_session(
            session_id    = session_id,
            plant_label   = data["plant_label"],
            crop_name     = data["crop_name"],
            disease_name  = data.get("disease_name", ""),
            notes         = data.get("notes", ""),
        )
        return jsonify({
            "success":    True,
            "session_id": session_id,
            "message":    f"Monitoring session '{data['plant_label']}' created.",
        }), 201
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@progression_bp.route("/api/sessions/<session_id>", methods=["GET"])
def get_session_route(session_id: str):
    """GET /api/sessions/<id> — Return session metadata."""
    row = get_session_by_id(session_id)
    if not row:
        return jsonify({"success": False, "error": "Session not found."}), 404
    return jsonify({"success": True, "session": row}), 200


@progression_bp.route("/api/sessions/<session_id>/link", methods=["POST"])
def link_prediction(session_id: str):
    """Link an existing prediction to this session. Requires login."""
    if not session.get("user_id"):
        return jsonify({
            "success": False,
            "error": "Sign in required to track plant health.",
            "login_required": True,
        }), 401

    data = request.get_json()
    pred_id = data.get("prediction_id") if data else None
    if not pred_id:
        return jsonify({"success": False, "error": "prediction_id is required."}), 400

    sess_row = get_session_by_id(session_id)
    if not sess_row:
        return jsonify({"success": False, "error": "Session not found."}), 404

    try:
        link_prediction_to_session(pred_id, session_id)
        return jsonify({"success": True, "message": "Prediction linked to session."}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@progression_bp.route("/api/sessions/<session_id>/progression", methods=["GET"])
def session_progression(session_id: str):
    """
    GET /api/sessions/<id>/progression
    Return full trend analysis for a monitoring session.
    All data is derived from stored AI prediction results — no forecasting.
    """
    sess_row = get_session_by_id(session_id)
    if not sess_row:
        return jsonify({"success": False, "error": "Session not found."}), 404

    try:
        preds    = get_session_predictions(session_id)
        analysis = analyse_progression(preds)
        return jsonify({
            "success":  True,
            "session":  sess_row,
            "analysis": analysis,
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@progression_bp.route("/api/alert-check/<session_id>", methods=["GET"])
def alert_check(session_id: str):
    """
    GET /api/alert-check/<id>
    Return only the alerts for a session (lightweight endpoint for dashboards).
    """
    preds = get_session_predictions(session_id)
    analysis = analyse_progression(preds)
    return jsonify({
        "success":  True,
        "alerts":   analysis["alerts"],
        "trend":    analysis["trend"],
        "scan_count": analysis["scan_count"],
    }), 200
