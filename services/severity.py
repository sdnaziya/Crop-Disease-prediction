"""
LeafTrack-SG Severity Assessment Service
Calculates infection percentage and classifies severity level.
"""
import numpy as np
from config import SEVERITY_LOW_MAX, SEVERITY_MODERATE_MAX


def calculate_severity(mask: np.ndarray, original_image: np.ndarray = None) -> dict:
    """
    Calculate infection percentage and severity level from a binary segmentation mask.

    Args:
        mask:           Binary mask (0 = background/healthy, 1 = infected).
                        Shape: (H, W) or (H, W, 1). Values should be 0 or 1.
        original_image: Optional original RGB image for leaf-pixel isolation
                        to avoid counting background pixels in the total.

    Returns:
        dict with keys:
            infection_percentage  – float, 0-100
            severity_level        – str: "Low" | "Moderate" | "High"
            infected_pixels       – int
            total_leaf_pixels     – int
            severity_color        – hex color code for UI
            severity_description  – human-readable explanation
    """
    # Ensure 2-D mask
    if mask.ndim == 3:
        mask = mask[:, :, 0]

    # Binarize (threshold at 0.5 to handle probability maps)
    binary_mask = (mask > 0.5).astype(np.uint8)

    infected_pixels = int(binary_mask.sum())

    # Determine total leaf pixels
    if original_image is not None:
        total_leaf_pixels = _count_leaf_pixels(original_image)
    else:
        total_leaf_pixels = binary_mask.size  # Fallback: entire image area

    # Avoid division-by-zero
    if total_leaf_pixels == 0:
        total_leaf_pixels = 1

    infection_pct = min(100.0, (infected_pixels / total_leaf_pixels) * 100.0)
    infection_pct = round(infection_pct, 2)

    # Classify severity
    if infection_pct < SEVERITY_LOW_MAX:
        level = "Low"
        color = "#4CAF50"
        description = (
            f"Approximately {infection_pct:.1f}% of the visible leaf area shows signs of infection. "
            "The disease is in an early stage. Prompt treatment can prevent further spread."
        )
    elif infection_pct < SEVERITY_MODERATE_MAX:
        level = "Moderate"
        color = "#FF9800"
        description = (
            f"Approximately {infection_pct:.1f}% of the visible leaf area is infected. "
            "The disease has spread significantly. Immediate intervention is recommended."
        )
    else:
        level = "High"
        color = "#F44336"
        description = (
            f"Approximately {infection_pct:.1f}% of the visible leaf area is severely infected. "
            "Extensive damage detected. Urgent treatment or removal may be necessary."
        )

    return {
        "infection_percentage": infection_pct,
        "severity_level": level,
        "infected_pixels": infected_pixels,
        "total_leaf_pixels": total_leaf_pixels,
        "severity_color": color,
        "severity_description": description,
        "disclaimer": (
            "This assessment is based on pixel-level image analysis. "
            "It is an estimate and not a confirmed field diagnosis. "
            "Always consult an agronomist for critical crop decisions."
        ),
    }


def _count_leaf_pixels(image: np.ndarray) -> int:
    """
    Estimate the number of actual LEAF pixels in the image, excluding
    background (white, black, grey, uniform-coloured backdrop).

    Uses a tighter HSV leaf-colour filter plus exclusion of very bright
    and very dark non-leaf regions.

    Formula used by the website:
        severity % = infected_leaf_pixels / total_leaf_pixels × 100
    """
    try:
        import cv2
        img_uint8 = image.astype(np.uint8)
        hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)

        # Broad green (healthy leaf tissue)
        green_mask = cv2.inRange(hsv,
                                  np.array([20,  15, 15]),
                                  np.array([100, 255, 255]))

        # Brown/yellow (diseased or dry leaf tissue)
        brown_mask = cv2.inRange(hsv,
                                  np.array([5,  20, 20]),
                                  np.array([40, 255, 230]))

        leaf_candidate = cv2.bitwise_or(green_mask, brown_mask)

        # Remove very bright background (white backdrop)
        gray = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2GRAY)
        _, bright = cv2.threshold(gray, 230, 255, cv2.THRESH_BINARY)

        # Remove very dark background (black backdrop)
        _, dark = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY_INV)

        # Remove low-saturation grey tones (grey/white backgrounds)
        saturation = hsv[:, :, 1]
        low_sat = (saturation < 20).astype(np.uint8) * 255

        exclude = cv2.bitwise_or(cv2.bitwise_or(bright, dark), low_sat)
        leaf_mask = cv2.bitwise_and(leaf_candidate, cv2.bitwise_not(exclude))

        # Morphological fill to close small holes inside the leaf
        kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
        leaf_mask = cv2.morphologyEx(leaf_mask, cv2.MORPH_CLOSE, kern, iterations=3)

        total = int(leaf_mask.sum() // 255)
        return max(total, 1)
    except Exception:
        return image.shape[0] * image.shape[1]
