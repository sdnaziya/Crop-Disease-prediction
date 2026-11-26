"""
LeafTrack-SG Prediction Service
Handles image preprocessing, classification inference, and result assembly.
"""
import os
import json
import numpy as np
from PIL import Image, ImageOps

import config
from services.severity import calculate_severity
from services.explainability import generate_gradcam, save_gradcam_images
from services.segmentation import load_segmentation_model, segment_leaf
from services.recommendations import get_recommendations


# ─── Module-level model cache ─────────────────────────────────────────────────
_classifier_model  = None
_segmentation_model = None
_class_names        = None


def load_models():
    """
    Load classifier and segmentation models into memory.
    Returns (classifier, segmentation_model, class_names, error_message).
    If a model file is missing, returns None for that model and an error message.
    """
    global _classifier_model, _segmentation_model, _class_names

    errors = []

    # ── Classifier ────────────────────────────────────────────────────────────
    if _classifier_model is None:
        if not os.path.exists(config.CLASSIFIER_MODEL_PATH):
            errors.append(
                f"Classifier model not found at {config.CLASSIFIER_MODEL_PATH}. "
                "Please run: python training/train_classifier.py"
            )
        else:
            try:
                import tensorflow as tf
                import keras
                _classifier_model = keras.models.load_model(
                    config.CLASSIFIER_MODEL_PATH, compile=False
                )
                print(f"[Prediction] Classifier loaded.")
            except Exception as e:
                errors.append(f"Failed to load classifier: {e}")

    # ── Class Names ───────────────────────────────────────────────────────────
    if _class_names is None:
        if os.path.exists(config.CLASS_NAMES_PATH):
            with open(config.CLASS_NAMES_PATH, "r") as f:
                _class_names = json.load(f)
        else:
            errors.append(
                f"Class names file not found at {config.CLASS_NAMES_PATH}. "
                "Please run: python training/train_classifier.py"
            )

    # ── Segmentation ──────────────────────────────────────────────────────────
    if _segmentation_model is None:
        if not os.path.exists(config.SEGMENTATION_MODEL_PATH):
            # Segmentation is optional for classification-only mode
            print("[Prediction] Segmentation model not found. "
                  "Run training/train_segmentation.py to enable it.")
        else:
            _segmentation_model = load_segmentation_model(config.SEGMENTATION_MODEL_PATH)

    return _classifier_model, _segmentation_model, _class_names, errors


def invalidate_model_cache():
    """
    Call this after retraining to force the next prediction to reload
    the model from disk without restarting Flask.
    """
    global _classifier_model, _segmentation_model, _class_names
    _classifier_model   = None
    _segmentation_model = None
    _class_names        = None
    print("[Prediction] Model cache cleared — will reload on next request.")


def preprocess_image(image_path: str, target_size: tuple = None) -> np.ndarray:
    """
    Load and preprocess an image for classifier inference.

    Uses [0, 1] normalization (divides by 255.0), matching exactly
    what the training script produces.
    Returns float32 array shape (1, H, W, 3).
    """
    if target_size is None:
        target_size = config.IMAGE_SIZE
    img = Image.open(image_path).convert("RGB")
    img = ImageOps.exif_transpose(img)                 # Fix EXIF rotation
    img = img.resize(target_size, Image.LANCZOS)
    arr = np.array(img).astype(np.float32) / 255.0     # Normalize to [0, 1]
    return np.expand_dims(arr, axis=0)                 # (1, H, W, 3)


def preprocess_image_legacy(image_path: str, target_size: tuple = None) -> np.ndarray:
    """
    Legacy preprocessing (divides by 255, range [0,1]).
    Used only if the loaded model was trained with the old normalization.
    """
    if target_size is None:
        target_size = config.IMAGE_SIZE
    img = Image.open(image_path).convert("RGB")
    img = ImageOps.exif_transpose(img)
    img = img.resize(target_size, Image.LANCZOS)
    arr = np.array(img).astype(np.float32) / 255.0
    return np.expand_dims(arr, axis=0)


def predict(image_path: str) -> dict:
    """
    Full prediction pipeline for a single image.

    1. Validate inputs
    2. Load models
    3. Preprocess image
    4. Classify disease
    5. Segment infected area
    6. Calculate severity
    7. Generate Grad-CAM
    8. Build recommendations
    9. Return structured result dict

    Returns a dict with all results, or raises ValueError with a user-friendly message.
    """
    # ── 1. Validate ───────────────────────────────────────────────────────────
    if not os.path.exists(image_path):
        raise ValueError(f"Image file not found: {image_path}")

    # ── 2. Load Models ────────────────────────────────────────────────────────
    classifier, seg_model, class_names, errors = load_models()

    if errors and classifier is None:
        raise ValueError(
            "Models are not available. " + " | ".join(errors) +
            "\n\nTo train the models, follow the instructions in README.md."
        )

    if class_names is None:
        raise ValueError(
            "Class names configuration is missing. "
            "Please run: python training/train_classifier.py"
        )

    # ── 3. Preprocess ─────────────────────────────────────────────────────────
    input_array = preprocess_image(image_path)

    # Keep a copy of the original image as numpy array for overlays
    orig_img = Image.open(image_path).convert("RGB")
    orig_img = ImageOps.exif_transpose(orig_img)
    orig_array = np.array(orig_img)

    # ── 3b. Basic image quality / leaf check ──────────────────────────────────
    quality_warning = _check_image_quality(orig_array)

    # ── 4. Classify ───────────────────────────────────────────────────────────
    predictions = classifier.predict(input_array, verbose=0)
    class_index = int(np.argmax(predictions[0]))
    confidence  = float(np.max(predictions[0]))
    class_label = class_names[class_index]

    # ── Uncertainty: Shannon entropy of softmax distribution ──────────────────
    probs       = predictions[0].astype(np.float64)
    entropy     = float(-np.sum(probs * np.log(probs + 1e-10)))
    max_entropy = float(np.log(len(probs)))
    uncertainty_score = float(np.clip(entropy / max_entropy, 0.0, 1.0))

    # Confidence threshold: below 35% the model cannot reliably identify the plant
    CONFIDENCE_THRESHOLD = 0.35
    is_uncertain    = (confidence < CONFIDENCE_THRESHOLD) or (uncertainty_score > 0.70)
    low_confidence  = confidence < CONFIDENCE_THRESHOLD
    high_entropy    = uncertainty_score > 0.70

    # Parse crop and disease from label
    crop_name, disease_name, is_healthy, leaf_name = _parse_class_label(class_label)

    # ── Handle Background_without_leaves prediction ───────────────────────────
    # The model is telling us this is not a leaf image at all.
    # Return a clear, honest result — no fake segmentation or severity.
    if class_label == "Background_without_leaves" or leaf_name == "No Leaf":
        supported_str = ", ".join(_get_supported_crops(class_names))
        return {
            "success": True,
            "class_label": class_label,
            "crop_name": "No Leaf",
            "leaf_name": "No Leaf Detected",
            "plant_name": "No Leaf",
            "disease_name": "Not a Leaf Image",
            "is_healthy": False,
            "confidence": round(confidence * 100, 2),
            "confidence_raw": confidence,
            "top5_predictions": [
                {"label": class_names[i], "confidence": float(predictions[0][i])}
                for i in np.argsort(predictions[0])[::-1][:5]
            ],
            "infection_percentage": 0.0,
            "severity_level": "None",
            "severity_color": "#9E9E9E",
            "severity_description": "No leaf was detected in this image.",
            "severity_disclaimer": "AI-based image analysis only.",
            "mask_b64": None,
            "overlay_b64": None,
            "gradcam_b64": None,
            "gradcam_overlay_b64": None,
            "symptoms": "",
            "description": (
                "The uploaded image does not appear to contain a recognisable crop leaf. "
                "Please upload a clear, close-up photograph of a single leaf against a "
                "plain or natural background."
            ),
            "immediate_actions": [
                "Upload a clear photograph of a single crop leaf.",
                "Ensure the leaf fills most of the image frame.",
                "Use natural lighting and avoid heavy shadows.",
            ],
            "prevention": [],
            "organic_options": "",
            "what_to_avoid": ["Avoid uploading images of soil, pots, full plants, or objects that are not leaves."],
            "general_tips": [f"Supported crops: {supported_str}."],
            "severity_actions": [],
            "field_management": {},
            "fungicide_guide": {},
            "protect_healthy": [],
            "farmer_advisory": (
                "The system could not detect a leaf in the uploaded image. "
                "Please upload a clear photograph of a single crop leaf."
            ),
            "segmentation_available": False,
            "model_warnings": errors,
            "quality_warning": "No recognisable leaf detected in this image.",
            "uncertainty_score": round(uncertainty_score * 100, 1),
            "is_uncertain": True,
            "uncertainty_message": (
                "No leaf was detected. "
                f"This model supports: {supported_str}. "
                "Please upload a clear photograph of a supported crop leaf."
            ),
            "supported_crops": _get_supported_crops(class_names),
            "prediction_id": None,
            "guest_mode": False,
        }

    # If confidence is too low, override to "Plant Not Identified"
    if low_confidence:
        crop_name     = "Unknown"
        disease_name  = "Not Identified"
        is_healthy    = False
        leaf_name     = "Plant Not Identified"
        supported_str  = ", ".join(_get_supported_crops(class_names))
        uncertainty_message = (
            f"Unable to confidently identify this crop or disease (confidence: {confidence*100:.1f}%). "
            "Please upload a clear leaf image from a supported crop. "
            f"Supported crops: {supported_str}."
        )
    elif high_entropy:
        uncertainty_message = (
            "The model's probability distribution is spread across multiple classes. "
            "Consider uploading a clearer, well-lit photograph of a single leaf."
        )
    else:
        uncertainty_message = ""

    # Top-5 predictions
    top5_indices = np.argsort(predictions[0])[::-1][:5]
    top5 = [
        {"label": class_names[i], "confidence": float(predictions[0][i])}
        for i in top5_indices
    ]

    # ── 5. Segmentation ───────────────────────────────────────────────────────
    seg_result      = None
    mask_b64        = None
    overlay_b64     = None
    binary_mask     = None

    if seg_model is not None:
        try:
            seg_result  = segment_leaf(seg_model, orig_array, config.SEG_IMAGE_SIZE)
            binary_mask = seg_result["mask_array"]
            mask_b64    = seg_result["mask_b64"]
            overlay_b64 = seg_result["overlay_b64"]
        except Exception as e:
            print(f"[Prediction] Segmentation failed: {e}")

    # If no trained segmentation model is available, generate a heuristic mask
    if binary_mask is None:
        binary_mask, overlay_b64, mask_b64 = _heuristic_mask(orig_array)

    # ── 6. Severity ───────────────────────────────────────────────────────────
    if is_healthy:
        severity_result = {
            "infection_percentage": 0.0,
            "severity_level": "None",
            "infected_pixels": 0,
            "total_leaf_pixels": binary_mask.size,
            "severity_color": "#4CAF50",
            "severity_description": "The leaf is healthy. No infection detected.",
            "disclaimer": "AI-based image analysis only.",
        }
    else:
        severity_result = calculate_severity(binary_mask, orig_array)

    # ── 7. Grad-CAM ───────────────────────────────────────────────────────────
    gradcam_b64     = None
    gradcam_overlay = None
    try:
        # Try to find the last conv layer name automatically
        layer_name = _find_gradcam_layer(classifier)
        gc = generate_gradcam(classifier, input_array, class_index, layer_name)
        gradcam_b64     = gc["heatmap_b64"]
        gradcam_overlay = gc["overlay_b64"]

        # Save to disk
        import uuid
        stem = uuid.uuid4().hex[:12]
        saved = save_gradcam_images(gc, config.UPLOADS_DIR, stem)
    except Exception as e:
        print(f"[Prediction] Grad-CAM failed: {e}")

    # ── 8. Recommendations ────────────────────────────────────────────────────
    recommendations = get_recommendations(class_label, is_healthy)

    # Severity-specific actions depend on the actual detected severity level
    from services.recommendations import get_severity_actions
    sev_level = severity_result.get("severity_level", "Moderate")
    severity_specific_actions = get_severity_actions(class_label, sev_level)

    # ── 9. Build Result ───────────────────────────────────────────────────────
    result = {
        "success": True,
        "class_label": class_label,
        "crop_name": crop_name,
        "leaf_name": leaf_name,
        "plant_name": crop_name,
        "disease_name": disease_name,
        "is_healthy": is_healthy,
        "confidence": round(confidence * 100, 2),
        "confidence_raw": confidence,
        "top5_predictions": top5,

        "infection_percentage": severity_result["infection_percentage"],
        "severity_level": severity_result["severity_level"],
        "severity_color": severity_result["severity_color"],
        "severity_description": severity_result["severity_description"],
        "severity_disclaimer": severity_result.get("disclaimer", ""),

        "mask_b64": mask_b64,
        "overlay_b64": overlay_b64,
        "gradcam_b64": gradcam_b64,
        "gradcam_overlay_b64": gradcam_overlay,

        # ── Standard recommendation fields ────────────────────────────────
        "symptoms":         recommendations.get("symptoms", ""),
        "description":      recommendations.get("description", ""),
        "immediate_actions": recommendations.get("immediate_actions", []),
        "prevention":       recommendations.get("prevention", []),
        "organic_options":  recommendations.get("organic_options", ""),
        "what_to_avoid":    recommendations.get("what_to_avoid", []),
        "general_tips":     recommendations.get("general_tips", []),

        # ── New extended fields ───────────────────────────────────────────
        "severity_actions":       severity_specific_actions,
        "field_management":       recommendations.get("field_management", {}),
        "fungicide_guide":        recommendations.get("fungicide_guide", {}),
        "protect_healthy":        recommendations.get("protect_healthy", []),
        "farmer_advisory":        recommendations.get("farmer_advisory", ""),

        "segmentation_available": seg_model is not None,
        "model_warnings": errors + ([quality_warning] if quality_warning else []),
        "quality_warning": quality_warning or "",
        "uncertainty_score":    round(uncertainty_score * 100, 1),
        "is_uncertain":         is_uncertain,
        "uncertainty_message":  uncertainty_message,
        "supported_crops":      _get_supported_crops(class_names),
    }
    return result


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _parse_class_label(label: str) -> tuple:
    """
    Parse a PlantVillage-style class label robustly.
    Handles every format variant found in the actual trained class_names.json:

      'Tomato___Early_blight'       → crop='Tomato',       disease='Early Blight',       leaf='Tomato Leaf'
      'Tomato_Early_blight'         → crop='Tomato',       disease='Early Blight',       leaf='Tomato Leaf'
      'Pepper__bell___Bacterial_spot'→ crop='Pepper Bell', disease='Bacterial Spot',     leaf='Pepper Bell Leaf'
      'Pepper__bell___healthy'      → crop='Pepper Bell',  disease='Healthy',            leaf='Pepper Bell Leaf'
      'Potato___healthy'            → crop='Potato',       disease='Healthy',            leaf='Potato Leaf'
    """
    # --- Step 1: special cases ---------------------------------------------------
    # Background_without_leaves is a dataset class, not a crop/disease
    if label == "Background_without_leaves":
        return "No Leaf", "Background Detected", False, "No Leaf"

    # --- Step 1b: split crop from disease -----------------------------------------
    # Try triple-underscore separator first (canonical PlantVillage format)
    if "___" in label:
        parts    = label.split("___", 1)
        crop_raw = parts[0]
        dis_raw  = parts[1]
    else:
        # Single-underscore variant (e.g. 'Tomato_Early_blight')
        # Match by known crop name prefixes
        known_crops = [
            "Tomato", "Potato", "Pepper", "Corn", "Apple", "Grape",
            "Strawberry", "Peach", "Cherry", "Blueberry", "Raspberry",
            "Soybean", "Squash", "Orange"
        ]
        crop_raw = "Unknown"
        dis_raw  = label
        label_lower = label.lower()
        for kc in known_crops:
            if label_lower.startswith(kc.lower() + "_"):
                crop_raw = label[:len(kc)]          # preserve original casing
                dis_raw  = label[len(kc) + 1:]      # strip "Crop_"
                break

    # --- Step 2: clean up each part ----------------------------------------------
    # Replace underscores with spaces, collapse any multiple spaces, title-case
    def clean(s: str) -> str:
        return " ".join(s.replace("_", " ").replace(",", "").split()).title()

    crop    = clean(crop_raw)
    disease = clean(dis_raw)

    # --- Step 3: derive leaf name ------------------------------------------------
    # e.g. "Tomato" → "Tomato Leaf", "Pepper Bell" → "Pepper Bell Leaf"
    if crop == "Unknown":
        leaf_name = "Unknown Leaf"
    else:
        leaf_name = f"{crop} Leaf"

    is_healthy = "healthy" in label.lower()
    # Return 4 values; callers that only unpack 3 still work (Python ignores extra)
    return crop, disease, is_healthy, leaf_name


def _check_image_quality(image_array: np.ndarray) -> str:
    """
    Heuristic checks for image quality and leaf presence.
    Returns a warning string if something looks wrong, or "" if the image is fine.
    Uses only basic numpy/cv2 operations — not a separate ML model.
    """
    try:
        import cv2
        img_uint8 = image_array.astype(np.uint8)

        # ── Blurriness check (Laplacian variance) ──────────────────────────
        gray = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2GRAY)
        blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
        if blur_score < 50:
            return (
                f"The uploaded image appears blurry (sharpness score: {blur_score:.0f}). "
                "Please upload a clearer, well-focused photograph of the leaf."
            )

        # ── Green content check — does the image contain leaf-like content? ─
        hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
        lower_green = np.array([25, 20, 20])
        upper_green = np.array([100, 255, 255])
        green_mask = cv2.inRange(hsv, lower_green, upper_green)
        green_pct = green_mask.sum() / (green_mask.size * 255) * 100

        # ── Brown/yellow content (diseased leaves may not be very green) ───
        lower_brown  = np.array([5,  30, 30])
        upper_brown  = np.array([40, 255, 220])
        brown_mask   = cv2.inRange(hsv, lower_brown, upper_brown)
        brown_pct    = brown_mask.sum() / (brown_mask.size * 255) * 100

        organic_pct = green_pct + brown_pct

        # Threshold lowered: the model itself detects non-leaf images.
        # This check only catches clearly non-botanical images (soil, objects).
        if organic_pct < 3.0:
            return (
                "This image does not appear to contain a recognisable leaf. "
                "Please upload a clear photograph of a crop leaf. "
                f"(Detected organic content: {organic_pct:.1f}%)"
            )

        # ── Brightness check — too dark or too washed out ──────────────────
        mean_brightness = gray.mean()
        if mean_brightness < 30:
            return "The image is too dark. Please use better lighting."
        if mean_brightness > 240:
            return "The image is overexposed (too bright). Please reduce lighting or exposure."

    except Exception:
        pass  # Never block inference on a quality check failure

    return ""


def _get_supported_crops(class_names: list) -> list:
    """Return unique crop names from the trained class list."""
    crops = set()
    for label in class_names:
        crop, _, _, _ = _parse_class_label(label)
        crops.add(crop)
    return sorted(crops)


def _find_gradcam_layer(model) -> str:
    """Find the last convolutional layer in the model for Grad-CAM."""
    target = config.GRADCAM_LAYER_NAME
    layer_names = [l.name for l in model.layers]
    if target in layer_names:
        return target
    # Fall back: find last layer whose name contains 'conv'
    for layer in reversed(model.layers):
        if "conv" in layer.name.lower():
            return layer.name
    # Last resort: second-to-last layer
    return model.layers[-2].name


def _heuristic_mask(image_array: np.ndarray) -> tuple:
    """
    Generate a colour-based heuristic segmentation mask when no trained
    U-Net model is available.

    Key fix: the mask is intersected with a leaf region mask so that
    background pixels are NEVER marked as infected. Only brownish/yellowish
    pixels that lie within the leaf area are highlighted.

    Returns (binary_mask, overlay_b64, mask_b64) where binary_mask is 1
    for infected leaf pixels and 0 for everything else.
    """
    import cv2
    from io import BytesIO

    img_uint8 = image_array.astype(np.uint8)
    img_bgr   = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2BGR)
    hsv       = cv2.cvtColor(img_bgr,   cv2.COLOR_BGR2HSV)

    # ── Step 1: Isolate the LEAF region (green + brown/yellow organic matter) ─
    # Broad green range
    leaf_green  = cv2.inRange(hsv, np.array([20,  15, 15]), np.array([100, 255, 255]))
    # Brown/yellow range (diseased or dry leaf tissue)
    leaf_brown  = cv2.inRange(hsv, np.array([5,   20, 20]), np.array([40,  255, 230]))
    leaf_region = cv2.bitwise_or(leaf_green, leaf_brown)

    # Remove clearly white/grey/black background
    gray = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2GRAY)
    _, bright_bg = cv2.threshold(gray, 230, 255, cv2.THRESH_BINARY)       # very white
    _, dark_bg   = cv2.threshold(gray, 20,  255, cv2.THRESH_BINARY_INV)   # very dark
    background   = cv2.bitwise_or(bright_bg, dark_bg)
    leaf_region  = cv2.bitwise_and(leaf_region, cv2.bitwise_not(background))

    # Morphological fill — close small holes inside leaves
    kern_leaf = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    leaf_region = cv2.morphologyEx(leaf_region, cv2.MORPH_CLOSE, kern_leaf, iterations=3)
    leaf_region = cv2.morphologyEx(leaf_region, cv2.MORPH_DILATE, kern_leaf, iterations=1)

    # ── Step 2: Detect INFECTED regions (brown/yellow/dark spots) ────────────
    # Brownish lesions
    dis_brown   = cv2.inRange(hsv, np.array([5,  40, 30]), np.array([30, 255, 180]))
    # Yellow chlorosis
    dis_yellow  = cv2.inRange(hsv, np.array([22, 60, 80]), np.array([38, 255, 255]))
    # Dark necrotic spots (low saturation, low value)
    dis_dark    = cv2.inRange(hsv, np.array([0,   0,  0]), np.array([180, 60, 70]))
    infected    = cv2.bitwise_or(cv2.bitwise_or(dis_brown, dis_yellow), dis_dark)

    # ── Step 3: Restrict infected mask to leaf region only ───────────────────
    # This is the key fix — background is never marked as infected
    infected = cv2.bitwise_and(infected, leaf_region)

    # Morphological cleanup
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    infected = cv2.morphologyEx(infected, cv2.MORPH_CLOSE, kern, iterations=2)
    infected = cv2.morphologyEx(infected, cv2.MORPH_OPEN,  kern, iterations=1)

    binary_mask = (infected > 127).astype(np.uint8)

    # ── Step 4: Build overlay — orange on infected, original elsewhere ────────
    from services.segmentation import _create_infection_overlay, _array_to_b64, _pil_to_b64
    overlay_arr = _create_infection_overlay(img_uint8, binary_mask)
    overlay_b64 = _array_to_b64(overlay_arr)

    mask_img = Image.fromarray((binary_mask * 255).astype(np.uint8))
    mask_b64 = _pil_to_b64(mask_img)

    return binary_mask, overlay_b64, mask_b64
