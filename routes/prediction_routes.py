"""
LeafTrack-SG – Prediction API Routes
"""
import os
import uuid
import json
from flask import Blueprint, request, jsonify, current_app, session
from werkzeug.utils import secure_filename

import config
from services.prediction import predict, invalidate_model_cache
from database.db import save_prediction

prediction_bp = Blueprint("prediction", __name__)

ALLOWED_EXTENSIONS = config.ALLOWED_EXTENSIONS
MAX_SIZE_MB = config.MAX_IMAGE_SIZE_MB


def allowed_file(filename: str) -> bool:
    return ("." in filename and
            filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS)


@prediction_bp.route("/api/predict", methods=["POST"])
def predict_disease():
    """
    POST /api/predict
    Form-data: file=<image file>
    Requires: authenticated session (login_required)
    """
    # ── Authentication check ──────────────────────────────────────────────────
    if not session.get("user_id"):
        return jsonify({
            "success": False,
            "error": "Please log in to continue.",
            "login_required": True,
        }), 401
    # ── Validate request ──────────────────────────────────────────────────────
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded."}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"success": False, "error": "No file selected."}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "error": f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        }), 400

    # ── Size check ────────────────────────────────────────────────────────────
    file.seek(0, 2)
    size_mb = file.tell() / (1024 * 1024)
    file.seek(0)
    if size_mb > MAX_SIZE_MB:
        return jsonify({
            "success": False,
            "error": f"File too large. Maximum allowed size is {MAX_SIZE_MB} MB."
        }), 400

    # ── Save temporarily ──────────────────────────────────────────────────────
    ext = secure_filename(file.filename).rsplit(".", 1)[-1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path   = os.path.join(config.UPLOADS_DIR, unique_name)
    os.makedirs(config.UPLOADS_DIR, exist_ok=True)
    file.save(save_path)

    try:
        # ── Run AI pipeline ───────────────────────────────────────────────────
        result = predict(save_path)

        # ── Persist to DB — user is always authenticated here ────────────────
        db_data = {
            "filename":        unique_name,
            "crop_name":       result.get("leaf_name", result.get("crop_name", "")),
            "disease_name":    result.get("disease_name", ""),
            "confidence":      result.get("confidence_raw", 0.0),
            "is_healthy":      result.get("is_healthy", False),
            "severity":        result.get("severity_level", ""),
            "infection_pct":   result.get("infection_percentage", 0.0),
            "gradcam_path":    "",
            "overlay_path":    "",
            "report_path":     "",
        }
        pred_id = save_prediction(db_data)
        result["prediction_id"] = pred_id
        result["guest_mode"]    = False

        from database.db import save_uncertainty
        save_uncertainty(pred_id, result.get("uncertainty_score", 0) / 100.0)

        return jsonify(result), 200

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 422

    except Exception as e:
        current_app.logger.error(f"Prediction error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "Internal server error during prediction."}), 500

    finally:
        # Clean up upload if not needed for report
        pass


@prediction_bp.route("/api/segment", methods=["POST"])
def segment_only():
    if not session.get("user_id"):
        return jsonify({"success": False, "error": "Please log in to continue.", "login_required": True}), 401
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded."}), 400

    file = request.files["file"]
    if not allowed_file(file.filename):
        return jsonify({"success": False, "error": "Unsupported file type."}), 400

    ext = secure_filename(file.filename).rsplit(".", 1)[-1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path   = os.path.join(config.UPLOADS_DIR, unique_name)
    file.save(save_path)

    try:
        from services.segmentation import load_segmentation_model, segment_leaf
        import numpy as np
        from PIL import Image, ImageOps

        model = load_segmentation_model(config.SEGMENTATION_MODEL_PATH)
        if model is None:
            return jsonify({
                "success": False,
                "error": "Segmentation model not available. Please train it first."
            }), 422

        img = Image.open(save_path).convert("RGB")
        img = ImageOps.exif_transpose(img)
        arr = np.array(img)

        seg_result = segment_leaf(model, arr, config.SEG_IMAGE_SIZE)

        from services.severity import calculate_severity
        severity = calculate_severity(seg_result["mask_array"], arr)

        return jsonify({
            "success": True,
            "mask_b64": seg_result["mask_b64"],
            "overlay_b64": seg_result["overlay_b64"],
            "infection_percentage": severity["infection_percentage"],
            "severity_level": severity["severity_level"],
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@prediction_bp.route("/api/explain", methods=["POST"])
def explain_only():
    if not session.get("user_id"):
        return jsonify({"success": False, "error": "Please log in to continue.", "login_required": True}), 401
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded."}), 400

    file = request.files["file"]
    if not allowed_file(file.filename):
        return jsonify({"success": False, "error": "Unsupported file type."}), 400

    ext = secure_filename(file.filename).rsplit(".", 1)[-1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path   = os.path.join(config.UPLOADS_DIR, unique_name)
    file.save(save_path)

    try:
        import tensorflow as tf
        import keras
        import numpy as np

        if not os.path.exists(config.CLASSIFIER_MODEL_PATH):
            return jsonify({
                "success": False,
                "error": "Classifier model not available."
            }), 422

        model = keras.models.load_model(
            config.CLASSIFIER_MODEL_PATH, compile=False
        )

        from services.prediction import preprocess_image
        from services.explainability import generate_gradcam

        img_arr = preprocess_image(save_path)
        preds   = model.predict(img_arr, verbose=0)
        class_idx = int(np.argmax(preds[0]))

        gc = generate_gradcam(model, img_arr, class_idx)

        return jsonify({
            "success": True,
            "heatmap_b64": gc["heatmap_b64"],
            "overlay_b64": gc["overlay_b64"],
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@prediction_bp.route("/api/reload-model", methods=["POST"])
def reload_model():
    """
    POST /api/reload-model
    Forces the prediction service to reload the model from disk on the next
    prediction request. Use this after retraining without restarting Flask.
    """
    try:
        invalidate_model_cache()
        model_exists   = os.path.exists(config.CLASSIFIER_MODEL_PATH)
        classes_exists = os.path.exists(config.CLASS_NAMES_PATH)
        return jsonify({
            "success": True,
            "message": "Model cache cleared. Next prediction will reload from disk.",
            "model_file_exists":   model_exists,
            "classes_file_exists": classes_exists,
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
