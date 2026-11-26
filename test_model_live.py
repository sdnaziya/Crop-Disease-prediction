"""
Test the full prediction pipeline end-to-end with both preprocessing methods.
Run: venv\Scripts\python.exe test_model_live.py
Results written to test_model_live.log
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageOps
import config

OUT = []
def p(s=""): OUT.append(s); print(s, flush=True)

import sys as _sys
class _Tee:
    def __init__(self): self._lines = OUT
    def write(self, s):
        if s.strip(): OUT.append(s.rstrip())
    def flush(self): pass
# Don't redirect stderr — TF warnings are noisy. Write our own file at end.

p("=" * 65)
p("FULL PIPELINE TEST")
p("=" * 65)

import keras
model = keras.models.load_model(config.CLASSIFIER_MODEL_PATH, compile=False)
with open(config.CLASS_NAMES_PATH) as f:
    class_names = json.load(f)
p(f"Classes: {class_names}")

upload_dir = config.UPLOADS_DIR
imgs = sorted(set(  # deduplicate by size+first-100-pixels
    fname for fname in os.listdir(upload_dir)
    if fname.lower().endswith(('.jpg','.jpeg','.png','.webp'))
))

H, W = config.IMAGE_SIZE
unique_imgs = {}
for fname in imgs[:10]:
    path = os.path.join(upload_dir, fname)
    arr = np.array(Image.open(path).convert("RGB"))
    key = arr.shape[0] * 1000 + arr.flatten()[:20].sum()
    if key not in unique_imgs:
        unique_imgs[key] = (fname, path)

p(f"\nUnique images to test: {len(unique_imgs)}\n")

for key, (fname, path) in unique_imgs.items():
    img = Image.open(path).convert("RGB")
    img = ImageOps.exif_transpose(img)

    p(f"--- {fname} ---")
    p(f"  Original size: {img.size}")

    for label, preprocess_fn in [
        ("OLD  /255",  lambda a: a.astype(np.float32) / 255.0),
        ("NEW  EfficientNet (-1..1)", lambda a: (a.astype(np.float32) / 127.5) - 1.0),
    ]:
        img_r = img.resize((H, W), Image.LANCZOS)
        arr   = np.array(img_r)
        arr_p = preprocess_fn(arr)
        inp   = np.expand_dims(arr_p, 0)
        pred  = model.predict(inp, verbose=0)[0]
        top3  = np.argsort(pred)[::-1][:3]
        top_conf = pred[top3[0]] * 100
        p(f"  [{label}]")
        for idx in top3:
            p(f"    {pred[idx]*100:5.1f}%  {class_names[idx]}")
        probs = pred.astype(np.float64)
        entropy = -np.sum(probs * np.log(probs + 1e-10))
        max_e   = np.log(len(probs))
        p(f"  Entropy: {entropy:.3f} / {max_e:.3f}  "
          f"Normalised: {entropy/max_e:.3f}  "
          f"Uncertain: {top_conf < 40 or entropy/max_e > 0.70}")
    p()

result_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_model_live.log")
with open(result_path, "w", encoding="utf-8") as f:
    f.write("\n".join(OUT))
print(f"Log saved to {result_path}", flush=True)
