"""
LeafTrack-SG Explainability Service – Grad-CAM
Generates gradient-weighted class activation maps for EfficientNetB0.
"""
import os
import numpy as np
import base64
from io import BytesIO
from PIL import Image


def generate_gradcam(model, image_array: np.ndarray, class_index: int,
                     layer_name: str = "top_conv") -> dict:
    """
    Generate Grad-CAM heatmap for a given image and predicted class.
    Compatible with Keras 3 / TensorFlow 2.22+.
    """
    import tensorflow as tf
    import keras

    # Find the target conv layer by name
    target_layer = None
    for layer in model.layers:
        if layer.name == layer_name:
            target_layer = layer
            break
    if target_layer is None:
        # Fall back to last layer with 'conv' in its name
        for layer in reversed(model.layers):
            if "conv" in layer.name.lower():
                target_layer = layer
                break
    if target_layer is None:
        raise ValueError("Could not find a convolutional layer for Grad-CAM.")

    # Build a sub-model: input → (conv_output, final predictions)
    grad_model = keras.Model(
        inputs=model.inputs,
        outputs=[target_layer.output, model.output]
    )

    with tf.GradientTape() as tape:
        inputs = tf.cast(image_array, tf.float32)
        # Watch the conv outputs (not inputs) so gradients flow correctly
        conv_outputs, predictions = grad_model(inputs, training=False)
        tape.watch(conv_outputs)
        loss = predictions[:, class_index]

    # Gradients of class score w.r.t. conv feature maps
    grads = tape.gradient(loss, conv_outputs)
    if grads is None:
        raise ValueError(
            f"Grad-CAM: gradient is None for layer '{target_layer.name}'. "
            "Layer may not be differentiable."
        )

    # Global-average-pool gradients over spatial dimensions → importance weights
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

    # Weight each feature map channel by its importance
    conv_map = conv_outputs[0]                              # (H, W, C)
    heatmap  = tf.reduce_sum(
        tf.multiply(pooled_grads, conv_map), axis=-1        # (H, W)
    )

    # ReLU + normalise to [0, 1]
    heatmap = tf.nn.relu(heatmap)
    heatmap = heatmap / (tf.reduce_max(heatmap) + 1e-8)
    heatmap = heatmap.numpy()

    # Resize to match input image spatial dimensions
    h, w = image_array.shape[1], image_array.shape[2]
    heatmap_resized = _resize_heatmap(heatmap, (w, h))

    # Apply colour map and create overlay
    heatmap_colored = _apply_colormap(heatmap_resized)
    # De-normalise from [0,1] back to [0,255] for the visual overlay
    orig_denorm  = np.clip(image_array[0] * 255.0, 0, 255).astype(np.uint8)
    overlay      = _create_overlay(orig_denorm, heatmap_colored, alpha=0.4)

    return {
        "heatmap_b64":   _array_to_b64(heatmap_colored),
        "overlay_b64":   _array_to_b64(overlay),
        "heatmap_array": heatmap_resized,
    }


def save_gradcam_images(gradcam_result: dict, output_dir: str, filename_stem: str) -> dict:
    """
    Save Grad-CAM images to disk and return file paths.

    Returns:
        dict with 'heatmap_path' and 'overlay_path'
    """
    os.makedirs(output_dir, exist_ok=True)
    heatmap_path = os.path.join(output_dir, f"{filename_stem}_gradcam.png")
    overlay_path  = os.path.join(output_dir, f"{filename_stem}_overlay.png")

    _b64_to_file(gradcam_result["heatmap_b64"], heatmap_path)
    _b64_to_file(gradcam_result["overlay_b64"], overlay_path)

    return {
        "heatmap_path": heatmap_path,
        "overlay_path": overlay_path,
    }


# ─── Internal Helpers ─────────────────────────────────────────────────────────

def _resize_heatmap(heatmap: np.ndarray, size: tuple) -> np.ndarray:
    """Resize a 2-D heatmap to (width, height) using Pillow."""
    img = Image.fromarray((heatmap * 255).astype(np.uint8))
    img = img.resize(size, Image.BILINEAR)
    return np.array(img).astype(np.float32) / 255.0


def _apply_colormap(heatmap: np.ndarray) -> np.ndarray:
    """Apply a jet-like colormap to a [0,1] heatmap, returning RGB uint8."""
    import cv2
    h_uint8 = (heatmap * 255).astype(np.uint8)
    colored  = cv2.applyColorMap(h_uint8, cv2.COLORMAP_JET)
    return cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)


def _create_overlay(original: np.ndarray, heatmap_rgb: np.ndarray,
                    alpha: float = 0.4) -> np.ndarray:
    """Blend heatmap over original image."""
    if original.shape[:2] != heatmap_rgb.shape[:2]:
        pil = Image.fromarray(heatmap_rgb)
        pil = pil.resize((original.shape[1], original.shape[0]), Image.BILINEAR)
        heatmap_rgb = np.array(pil)
    overlay = (original.astype(np.float32) * (1 - alpha) +
               heatmap_rgb.astype(np.float32) * alpha).astype(np.uint8)
    return overlay


def _array_to_b64(arr: np.ndarray) -> str:
    """Convert an RGB uint8 numpy array to a base64 PNG string."""
    img = Image.fromarray(arr.astype(np.uint8))
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def _b64_to_file(b64_str: str, path: str):
    """Write a base64 PNG string to a file."""
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64_str))
