"""Quick TensorFlow verification — writes results to verify_tf.log"""
import sys, os

log_path = os.path.join(os.path.dirname(__file__), "verify_tf.log")

lines = []
lines.append(f"Python: {sys.version}")

try:
    import tensorflow as tf
    lines.append(f"TensorFlow: {tf.__version__}  OK")
    try:
        model_cls = tf.keras.applications.EfficientNetB0
        lines.append(f"EfficientNetB0: available  OK")
    except Exception as e:
        lines.append(f"EfficientNetB0 ERROR: {e}")
    try:
        import keras
        lines.append(f"Keras: {keras.__version__}  OK")
    except Exception as e:
        lines.append(f"Keras ERROR: {e}")
except ImportError as e:
    lines.append(f"TensorFlow IMPORT ERROR: {e}")

# Other packages
for pkg, attr in [
    ("flask",       "__version__"),
    ("numpy",       "__version__"),
    ("cv2",         "__version__"),
    ("sklearn",     "__version__"),
    ("matplotlib",  "__version__"),
    ("reportlab",   "Version"),
    ("PIL",         "__version__"),
]:
    try:
        mod = __import__(pkg)
        ver = getattr(mod, attr, "?")
        lines.append(f"{pkg}: {ver}  OK")
    except ImportError as e:
        lines.append(f"{pkg} MISSING: {e}")

result = "\n".join(lines)
with open(log_path, "w") as f:
    f.write(result + "\n")

print(result)
