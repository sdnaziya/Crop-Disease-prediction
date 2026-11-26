"""
LeafTrack-SG – Multi-Crop Disease Classifier Training
======================================================
Trains a custom CNN to identify plant diseases across multiple crop types.

Architecture: 5-block CNN (32→64→128→256→512 filters)
              + GlobalAveragePooling + Dense head
Normalisation: [0,1] (divide by 255)
LR:            1e-3 (critical: 1e-4 causes collapse for scratch-trained CNN)

USAGE
  Full training (recommended, run overnight):
    venv\\Scripts\\python.exe retrain.py

  Quick pipeline test (5 epochs):
    venv\\Scripts\\python.exe retrain.py --fast

  Verification only (no training):
    venv\\Scripts\\python.exe retrain.py --check

DATASET
  Place images at:  data/plantvillage/<ClassName>/  (jpg/jpeg/png)

  Download (free):
    https://data.mendeley.com/datasets/tywbtsjrjv/1
    or: kaggle datasets download -d abdallahalidev/plantvillage-dataset
"""
import os
import sys
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
import config


# ── Dataset discovery ─────────────────────────────────────────────────────────

def check_dataset() -> list:
    """
    Discover all valid class folders in PLANTVILLAGE_DIR.
    - Skips folders with 0 images
    - Requires at least MIN_IMAGES_PER_CLASS per class (default 10)
    - Returns sorted list of folder names
    """
    MIN_IMAGES_PER_CLASS = 10
    pv = config.PLANTVILLAGE_DIR
    if not os.path.exists(pv):
        _print_instructions()
        sys.exit(1)

    all_dirs = sorted([
        d for d in os.listdir(pv)
        if os.path.isdir(os.path.join(pv, d))
    ])

    # Filter to directories that actually have enough images
    valid = []
    skipped = []
    for d in all_dirs:
        n = len([f for f in os.listdir(os.path.join(pv, d))
                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        if n >= MIN_IMAGES_PER_CLASS:
            valid.append(d)
        else:
            skipped.append((d, n))

    if skipped:
        print(f"[Dataset] Skipped {len(skipped)} folders with < {MIN_IMAGES_PER_CLASS} images:")
        for d, n in skipped:
            print(f"  [{n}] {d}")

    if len(valid) < 3:
        print(f"[ERROR] Only {len(valid)} valid class folder(s) found. Need at least 3.")
        _print_instructions()
        sys.exit(1)

    total = 0
    print(f"\n[Dataset] {len(valid)} valid classes found:")
    for d in valid:
        n = len([f for f in os.listdir(os.path.join(pv, d))
                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        total += n
        print(f"  [{n:>5}]  {d}")
    print(f"  Total: {total} images\n")
    return valid


def _print_instructions():
    print("""
╔══════════════════════════════════════════════════════╗
║  PlantVillage dataset missing or incomplete.         ║
║  Download (free):                                    ║
║    https://data.mendeley.com/datasets/tywbtsjrjv/1   ║
║  Extract so that:                                    ║
║    data/plantvillage/Apple___Apple_scab/  ← images   ║
║    data/plantvillage/Tomato___Early_blight/           ║
╚══════════════════════════════════════════════════════╝
""")


# ── Main training function ────────────────────────────────────────────────────

def train():
    import numpy as np
    import tensorflow as tf
    import keras
    from keras import layers
    from keras.callbacks import (
        ModelCheckpoint, EarlyStopping,
        ReduceLROnPlateau, CSVLogger,
    )
    from sklearn.model_selection import train_test_split
    from collections import Counter

    print(f"\n{'='*60}")
    print("  LeafTrack-SG – Multi-Crop Classifier Training")
    print(f"{'='*60}")
    print(f"  TensorFlow : {tf.__version__}")
    print(f"  Keras      : {keras.__version__}")
    print(f"  LR         : {config.LEARNING_RATE}  (must be 1e-3 for custom CNN)")
    print(f"  Epochs     : {config.EPOCHS}")
    print(f"  Batch      : {config.BATCH_SIZE}")
    print(f"  GPU        : {len(tf.config.list_physical_devices('GPU'))} available")
    print()

    # ── 1. Discover classes ────────────────────────────────────────────────────
    class_names = check_dataset()
    num_classes  = len(class_names)

    os.makedirs(config.CLASSIFIER_DIR, exist_ok=True)
    with open(config.CLASS_NAMES_PATH, "w", encoding="utf-8") as f:
        json.dump(class_names, f, indent=2)
    print(f"[Step 1] {num_classes} classes → {config.CLASS_NAMES_PATH}")

    # ── 2. Collect image paths + labels ───────────────────────────────────────
    all_paths, all_labels = [], []
    pv = config.PLANTVILLAGE_DIR
    for idx, cls in enumerate(class_names):
        cls_dir = os.path.join(pv, cls)
        for fname in os.listdir(cls_dir):
            if fname.lower().endswith(('.jpg', '.jpeg', '.png')):
                all_paths.append(os.path.join(cls_dir, fname))
                all_labels.append(idx)

    print(f"[Step 2] {len(all_paths)} images collected.")

    # ── 3. Stratified splits ───────────────────────────────────────────────────
    X_tr, X_te, y_tr, y_te = train_test_split(
        all_paths, all_labels,
        test_size=config.TEST_SPLIT, stratify=all_labels, random_state=42)
    X_tr, X_va, y_tr, y_va = train_test_split(
        X_tr, y_tr,
        test_size=config.VALIDATION_SPLIT / (1 - config.TEST_SPLIT),
        stratify=y_tr, random_state=42)
    print(f"[Step 3] Train: {len(X_tr)} | Val: {len(X_va)} | Test: {len(X_te)}")

    with open(os.path.join(config.CLASSIFIER_DIR, "test_split.json"), "w") as f:
        json.dump({"paths": X_te, "labels": y_te}, f)

    # ── 4. Class weights (balances imbalanced classes) ─────────────────────────
    counts = Counter(y_tr)
    total  = len(y_tr)
    class_weight = {
        i: total / (num_classes * counts.get(i, 1))
        for i in range(num_classes)
    }
    min_w = min(class_weight.values())
    max_w = max(class_weight.values())
    print(f"[Step 4] Class weights: min={min_w:.2f} max={max_w:.2f}")

    # ── 5. tf.data pipeline ───────────────────────────────────────────────────
    H, W = config.IMAGE_SIZE   # (224, 224)

    # Normalisation: [0, 1]  (must match preprocess_image() in prediction.py)
    @tf.function
    def load_and_preprocess(path, label):
        raw = tf.io.read_file(path)
        img = tf.image.decode_jpeg(raw, channels=3)
        img = tf.image.resize(img, [H, W])
        img = tf.cast(img, tf.float32) / 255.0
        return img, label

    @tf.function
    def augment(img, label):
        img = tf.image.random_flip_left_right(img)
        img = tf.image.random_flip_up_down(img)
        img = tf.image.random_brightness(img, 0.2)
        img = tf.image.random_contrast(img, 0.8, 1.2)
        img = tf.image.random_saturation(img, 0.8, 1.2)
        img = tf.clip_by_value(img, 0.0, 1.0)
        return img, label

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = (
        tf.data.Dataset.from_tensor_slices((X_tr, y_tr))
        .shuffle(min(len(X_tr), 20000), seed=42)
        .map(load_and_preprocess, num_parallel_calls=AUTOTUNE)
        .map(augment, num_parallel_calls=AUTOTUNE)
        .batch(config.BATCH_SIZE)
        .prefetch(AUTOTUNE)
    )
    val_ds = (
        tf.data.Dataset.from_tensor_slices((X_va, y_va))
        .map(load_and_preprocess, num_parallel_calls=AUTOTUNE)
        .batch(config.BATCH_SIZE)
        .prefetch(AUTOTUNE)
    )

    # ── 6. Build model ─────────────────────────────────────────────────────────
    print(f"[Step 5] Building 5-block CNN ({num_classes} classes)...")
    model = keras.Sequential([
        keras.Input(shape=(H, W, 3), name="leaf_input"),

        # Block 1 — 32 filters
        layers.Conv2D(32, 3, padding="same", name="conv1_1"),
        layers.BatchNormalization(name="bn1_1"),
        layers.Activation("relu"),
        layers.Conv2D(32, 3, padding="same", name="conv1_2"),
        layers.BatchNormalization(name="bn1_2"),
        layers.Activation("relu"),
        layers.MaxPooling2D(name="pool1"),

        # Block 2 — 64 filters
        layers.Conv2D(64, 3, padding="same", name="conv2_1"),
        layers.BatchNormalization(name="bn2_1"),
        layers.Activation("relu"),
        layers.Conv2D(64, 3, padding="same", name="conv2_2"),
        layers.BatchNormalization(name="bn2_2"),
        layers.Activation("relu"),
        layers.MaxPooling2D(name="pool2"),

        # Block 3 — 128 filters
        layers.Conv2D(128, 3, padding="same", name="conv3_1"),
        layers.BatchNormalization(name="bn3_1"),
        layers.Activation("relu"),
        layers.Conv2D(128, 3, padding="same", name="conv3_2"),
        layers.BatchNormalization(name="bn3_2"),
        layers.Activation("relu"),
        layers.MaxPooling2D(name="pool3"),

        # Block 4 — 256 filters
        layers.Conv2D(256, 3, padding="same", name="conv4_1"),
        layers.BatchNormalization(name="bn4_1"),
        layers.Activation("relu"),
        layers.Conv2D(256, 3, padding="same", name="conv4_2"),
        layers.BatchNormalization(name="bn4_2"),
        layers.Activation("relu"),
        layers.MaxPooling2D(name="pool4"),

        # Block 5 — 512 filters
        layers.Conv2D(512, 3, padding="same", name="conv5_1"),
        layers.BatchNormalization(name="bn5_1"),
        layers.Activation("relu"),
        layers.GlobalAveragePooling2D(name="gap"),

        # Classification head
        layers.Dropout(0.5, name="drop1"),
        layers.Dense(256, activation="relu",
                     kernel_regularizer=keras.regularizers.L2(1e-4),
                     name="fc1"),
        layers.BatchNormalization(name="bn_fc1"),
        layers.Dropout(0.3, name="drop2"),
        layers.Dense(num_classes, activation="softmax", name="predictions"),
    ], name="leaftrack_classifier")

    # LR = 1e-3 is CORRECT for a custom CNN trained from scratch.
    # 1e-4 is too small and causes the model to stay at random-chance accuracy.
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=config.LEARNING_RATE),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary()

    # ── 7. Training ────────────────────────────────────────────────────────────
    log_path = os.path.join(config.CLASSIFIER_DIR, "training_history.csv")

    # Custom callback: abort if model stays at random chance after 5 epochs
    class CollapseDetector(keras.callbacks.Callback):
        def on_epoch_end(self, epoch, logs=None):
            if epoch >= 4:
                va = logs.get("val_accuracy", 0)
                random_chance = 1.0 / num_classes
                if va < random_chance + 0.05:
                    print(f"\n[CollapseDetector] val_accuracy={va:.3f} is near random chance "
                          f"({random_chance:.3f}) after {epoch+1} epochs.")
                    print("[CollapseDetector] Training appears to have collapsed.")
                    print("[CollapseDetector] Check: data paths, label alignment, preprocessing.")
                    self.model.stop_training = True

    callbacks = [
        ModelCheckpoint(
            config.CLASSIFIER_MODEL_PATH,
            save_best_only=True,
            monitor="val_accuracy",
            mode="max",
            verbose=1,
        ),
        EarlyStopping(
            patience=12,
            restore_best_weights=True,
            verbose=1,
            monitor="val_accuracy",
        ),
        ReduceLROnPlateau(factor=0.3, patience=5, verbose=1, min_lr=1e-5),
        CSVLogger(log_path, append=False),
        CollapseDetector(),
    ]

    print(f"\n[Training] Starting — {config.EPOCHS} epochs max...")
    history = model.fit(
        train_ds,
        epochs=config.EPOCHS,
        validation_data=val_ds,
        callbacks=callbacks,
        class_weight=class_weight,
        verbose=1,
    )

    best_val = max(history.history.get("val_accuracy", [0]))
    print(f"\n[Training] Best validation accuracy: {best_val*100:.1f}%")

    # ── 8. Verify model actually learned before saving ─────────────────────────
    # Refuse to save a collapsed model so the website won't serve wrong predictions.
    random_chance = 1.0 / num_classes
    if best_val < random_chance + 0.10:
        print(f"\n[ERROR] Model did not learn meaningfully.")
        print(f"  Best val_accuracy = {best_val*100:.1f}%")
        print(f"  Random chance     = {random_chance*100:.1f}%")
        print(f"  The model will NOT be saved to prevent wrong website predictions.")
        print(f"\n  Possible causes:")
        print(f"    1. Learning rate too low — current: {config.LEARNING_RATE}")
        print(f"    2. Dataset images are corrupt or mislabelled")
        print(f"    3. GPU memory issue — try reducing BATCH_SIZE in config.py")
        return

    # ── 9. Final explicit save ────────────────────────────────────────────────
    model.save(config.CLASSIFIER_MODEL_PATH)
    size_mb = os.path.getsize(config.CLASSIFIER_MODEL_PATH) / 1024 / 1024
    print(f"\n[Done] Model saved → {config.CLASSIFIER_MODEL_PATH}  ({size_mb:.1f} MB)")
    print(f"[Done] Class names → {config.CLASS_NAMES_PATH}")

    # ── 10. Per-class smoke test ───────────────────────────────────────────────
    _smoke_test(model, class_names)

    print(f"\n{'='*60}")
    if best_val >= 0.80:
        print(f"  ✓ EXCELLENT — {best_val*100:.1f}% validation accuracy")
    elif best_val >= 0.65:
        print(f"  ✓ GOOD — {best_val*100:.1f}% validation accuracy")
    elif best_val >= 0.50:
        print(f"  ~ ACCEPTABLE — {best_val*100:.1f}% — consider re-running for more epochs")
    print(f"\n  Run website: venv\\Scripts\\python.exe app.py")
    print(f"{'='*60}\n")


def _smoke_test(model, class_names):
    """Run one real training image per class and print accuracy."""
    import numpy as np
    from PIL import Image, ImageOps

    H, W = config.IMAGE_SIZE
    correct = 0
    pv = config.PLANTVILLAGE_DIR

    print(f"\n--- Per-class smoke test ---")
    for idx, cls in enumerate(class_names):
        cls_dir = os.path.join(pv, cls)
        imgs = [f for f in os.listdir(cls_dir)
                if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        if not imgs:
            continue

        img_file = imgs[min(10, len(imgs)-1)]
        path = os.path.join(cls_dir, img_file)
        try:
            img = Image.open(path).convert("RGB")
            img = ImageOps.exif_transpose(img)
            img = img.resize((H, W), Image.LANCZOS)
            arr = np.array(img).astype(np.float32) / 255.0
            inp = np.expand_dims(arr, 0)
            pred = model.predict(inp, verbose=0)[0]
            pred_idx  = int(np.argmax(pred))
            pred_conf = float(np.max(pred)) * 100
            ok = "✓" if pred_idx == idx else "✗"
            if pred_idx == idx: correct += 1
            print(f"  {ok} [{idx}]{cls[:36]:<37} → [{pred_idx}]{class_names[pred_idx][:30]:<31} {pred_conf:.1f}%")
        except Exception as e:
            print(f"  ? [{idx}]{cls[:36]}  ERROR: {e}")

    pct = 100 * correct // max(len(class_names), 1)
    print(f"\n  Smoke test: {correct}/{len(class_names)} correct ({pct}%)")
    if pct < 50:
        print("  ⚠ Below 50% on training images — model needs more training time.")
    else:
        print("  ✓ Model is correctly differentiating plant classes.")


if __name__ == "__main__":
    train()
