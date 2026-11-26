"""
LeafTrack-SG Segmentation Service
Loads the U-Net model and runs inference to segment infected leaf regions.
"""
import os
import numpy as np
from PIL import Image
import base64
from io import BytesIO


def load_segmentation_model(model_path: str):
    """
    Load the trained U-Net segmentation model.
    Returns None if model file doesn't exist.
    """
    if not os.path.exists(model_path):
        return None
    import keras
    model = keras.models.load_model(model_path, compile=False)
    print(f"[Segmentation] Model loaded from {model_path}")
    return model


def segment_leaf(model, image_array: np.ndarray, seg_size: tuple = (256, 256)) -> dict:
    """
    Run segmentation inference on a preprocessed image.

    Args:
        model:       Loaded U-Net Keras model.
        image_array: Original image as numpy array (H, W, 3), uint8 or float.
        seg_size:    Input size expected by U-Net (W, H).

    Returns:
        dict with:
            mask_array   – 2D binary numpy array (H, W), values 0 or 1
            overlay_b64  – base64-encoded PNG of colored overlay
            mask_b64     – base64-encoded PNG of the grayscale mask
    """
    # Prepare input
    pil_img = Image.fromarray(image_array.astype(np.uint8))
    pil_resized = pil_img.resize(seg_size, Image.BILINEAR)
    input_arr = np.array(pil_resized).astype(np.float32) / 255.0
    input_arr = np.expand_dims(input_arr, axis=0)  # (1, H, W, 3)

    # Predict
    pred = model.predict(input_arr, verbose=0)  # (1, H, W, 1)
    mask = pred[0, :, :, 0]                     # (H, W) values 0-1

    # Resize mask back to original image size
    orig_h, orig_w = image_array.shape[:2]
    mask_pil = Image.fromarray((mask * 255).astype(np.uint8))
    mask_pil = mask_pil.resize((orig_w, orig_h), Image.BILINEAR)
    mask_arr_full = np.array(mask_pil).astype(np.float32) / 255.0

    # Binary mask
    binary_mask = (mask_arr_full > 0.5).astype(np.uint8)

    # Create colored overlay
    overlay = _create_infection_overlay(image_array.astype(np.uint8), binary_mask)

    # Mask as grayscale PNG
    mask_img = Image.fromarray((binary_mask * 255).astype(np.uint8))

    return {
        "mask_array": binary_mask,
        "mask_full_prob": mask_arr_full,
        "overlay_b64": _array_to_b64(overlay),
        "mask_b64": _pil_to_b64(mask_img),
    }


def _create_infection_overlay(original: np.ndarray,
                               binary_mask: np.ndarray,
                               alpha: float = 0.45) -> np.ndarray:
    """
    Overlay infected regions in red-orange on the original image.
    """
    overlay = original.copy().astype(np.float32)
    # Create a colored mask: red channel boosted, green/blue reduced
    color_mask = np.zeros_like(original, dtype=np.float32)
    color_mask[:, :, 0] = binary_mask * 220   # Red
    color_mask[:, :, 1] = binary_mask * 60    # slight orange tint
    color_mask[:, :, 2] = binary_mask * 20    # minimal blue

    mask_3d = np.stack([binary_mask, binary_mask, binary_mask], axis=-1)
    overlay = np.where(
        mask_3d,
        overlay * (1 - alpha) + color_mask * alpha,
        overlay,
    )
    return np.clip(overlay, 0, 255).astype(np.uint8)


def _array_to_b64(arr: np.ndarray) -> str:
    img = Image.fromarray(arr.astype(np.uint8))
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _pil_to_b64(img: Image.Image) -> str:
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")
