"""
Test plant identification with both preprocessing methods.
Writes results to test_identity.log
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import keras
from PIL import Image, ImageOps
import config

OUT = []
def p(s=""): OUT.append(str(s)); print(s, flush=True)

model = keras.models.load_model(config.CLASSIFIER_MODEL_PATH, compile=False)
with open(config.CLASS_NAMES_PATH, encoding="utf-8") as f:
    class_names = json.load(f)

p(f"Model size: {os.path.getsize(config.CLASSIFIER_MODEL_PATH)/1024/1024:.1f} MB")
p(f"Classes: {len(class_names)}")
p(f"Model input shape: {model.input_shape}")
p(f"Model output shape: {model.output_shape}")

# Count model layers to determine architecture
layer_count = len(model.layers)
p(f"Model layers: {layer_count}")
first_layer_name = model.layers[0].name if model.layers else "?"
p(f"First layer: {first_layer_name}")

H, W = 224, 224
pv = config.PLANTVILLAGE_DIR

# Test one image per class with BOTH preprocessing methods
p(f"\n{'='*80}")
p("TESTING BOTH PREPROCESSING METHODS ON REAL TRAINING IMAGES")
p(f"{'='*80}")

for idx, cls in enumerate(class_names):
    cls_dir = os.path.join(pv, cls)
    imgs = [f for f in os.listdir(cls_dir) if f.lower().endswith(('.jpg','.jpeg','.png'))]
    if not imgs:
        continue
    img_path = os.path.join(cls_dir, imgs[min(10, len(imgs)-1)])

    try:
        img = Image.open(img_path).convert("RGB")
        img = ImageOps.exif_transpose(img)
        img = img.resize((H, W), Image.LANCZOS)
        arr_raw = np.array(img).astype(np.float32)

        # Method A: /255.0 → [0, 1]  (custom CNN normalization)
        arr_a = arr_raw / 255.0
        pred_a = model.predict(np.expand_dims(arr_a, 0), verbose=0)[0]
        top_a = int(np.argmax(pred_a))
        conf_a = float(np.max(pred_a)) * 100

        # Method B: (x/127.5)-1 → [-1, 1]  (EfficientNet normalization)
        arr_b = (arr_raw / 127.5) - 1.0
        pred_b = model.predict(np.expand_dims(arr_b, 0), verbose=0)[0]
        top_b = int(np.argmax(pred_b))
        conf_b = float(np.max(pred_b)) * 100

        ok_a = "✓" if top_a == idx else "✗"
        ok_b = "✓" if top_b == idx else "✗"

        p(f"\n  TRUE: [{idx}] {cls}")
        p(f"  A [/255]:  {ok_a} pred=[{top_a}] {class_names[top_a]:<40} {conf_a:.1f}%")
        p(f"  B [-1,1]:  {ok_b} pred=[{top_b}] {class_names[top_b]:<40} {conf_b:.1f}%")
    except Exception as e:
        p(f"\n  ERROR on {cls}: {e}")

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_identity.log")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(OUT))
p(f"\nLog → {LOG}")
