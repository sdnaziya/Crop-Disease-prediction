"""
LeafTrack-SG – U-Net Segmentation Training Script
==================================================
Trains a U-Net model for infected leaf region segmentation.

Usage:
    python training/train_segmentation.py

Requires:
    data/segmentation/images/  – leaf images
    data/segmentation/masks/   – binary masks (white=infected, black=background)

    If you don't have annotated masks, run first:
    python training/prepare_segmentation_masks.py --approach b
"""
import os
import sys
import json
import numpy as np
from PIL import Image
from tqdm import tqdm

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
import config


# ─── Dice Loss / Metric ───────────────────────────────────────────────────────
def dice_coefficient(y_true, y_pred, smooth=1.0):
    import tensorflow as tf
    y_true_f = tf.cast(tf.reshape(y_true, [-1]), tf.float32)
    y_pred_f = tf.cast(tf.reshape(y_pred, [-1]), tf.float32)
    intersection = tf.reduce_sum(y_true_f * y_pred_f)
    return (2.0 * intersection + smooth) / (
        tf.reduce_sum(y_true_f) + tf.reduce_sum(y_pred_f) + smooth
    )


def dice_loss(y_true, y_pred):
    return 1.0 - dice_coefficient(y_true, y_pred)


def combined_loss(y_true, y_pred):
    import tensorflow as tf
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    return bce + dice_loss(y_true, y_pred)


def iou_metric(y_true, y_pred, smooth=1.0):
    import tensorflow as tf
    y_true_f = tf.cast(tf.reshape(y_true, [-1]), tf.float32)
    y_pred_f = tf.cast(tf.reshape(y_pred, [-1]), tf.float32)
    intersection = tf.reduce_sum(y_true_f * y_pred_f)
    union = tf.reduce_sum(y_true_f) + tf.reduce_sum(y_pred_f) - intersection
    return (intersection + smooth) / (union + smooth)


# ─── U-Net Architecture ───────────────────────────────────────────────────────
def build_unet(input_shape=(256, 256, 3), num_classes=1):
    """
    Standard U-Net with VGG-style encoder.
    Suitable for binary leaf segmentation.
    """
    import tensorflow as tf
    import keras
    from keras import layers, Model

    inputs = keras.Input(shape=input_shape)

    # ── Encoder ───────────────────────────────────────────────────────────────
    def encoder_block(x, filters, dropout=0.0):
        x = layers.Conv2D(filters, 3, padding="same", activation="relu",
                          kernel_initializer="he_normal")(x)
        x = layers.BatchNormalization()(x)
        x = layers.Conv2D(filters, 3, padding="same", activation="relu",
                          kernel_initializer="he_normal")(x)
        x = layers.BatchNormalization()(x)
        if dropout > 0:
            x = layers.Dropout(dropout)(x)
        skip = x
        x = layers.MaxPooling2D(2)(x)
        return x, skip

    x, skip1 = encoder_block(inputs, 64)
    x, skip2 = encoder_block(x, 128)
    x, skip3 = encoder_block(x, 256)
    x, skip4 = encoder_block(x, 512, dropout=0.3)

    # ── Bottleneck ────────────────────────────────────────────────────────────
    x = layers.Conv2D(1024, 3, padding="same", activation="relu",
                      kernel_initializer="he_normal")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.5)(x)
    x = layers.Conv2D(1024, 3, padding="same", activation="relu",
                      kernel_initializer="he_normal")(x)
    x = layers.BatchNormalization()(x)

    # ── Decoder ───────────────────────────────────────────────────────────────
    def decoder_block(x, skip, filters, dropout=0.0):
        x = layers.Conv2DTranspose(filters, 2, strides=2, padding="same")(x)
        x = layers.Concatenate()([x, skip])
        x = layers.Conv2D(filters, 3, padding="same", activation="relu",
                          kernel_initializer="he_normal")(x)
        x = layers.BatchNormalization()(x)
        x = layers.Conv2D(filters, 3, padding="same", activation="relu",
                          kernel_initializer="he_normal")(x)
        x = layers.BatchNormalization()(x)
        if dropout > 0:
            x = layers.Dropout(dropout)(x)
        return x

    x = decoder_block(x, skip4, 512, dropout=0.3)
    x = decoder_block(x, skip3, 256)
    x = decoder_block(x, skip2, 128)
    x = decoder_block(x, skip1, 64)

    # Output layer
    outputs = layers.Conv2D(num_classes, 1, activation="sigmoid")(x)

    model = Model(inputs, outputs, name="unet_leaftrack")
    return model


# ─── Dataset Loading ──────────────────────────────────────────────────────────
def load_dataset(img_dir, mask_dir, img_size):
    """Load image-mask pairs into numpy arrays."""
    img_files  = sorted([f for f in os.listdir(img_dir)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])
    mask_files = sorted([f for f in os.listdir(mask_dir)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])

    # Build stem lookup
    img_stems  = {os.path.splitext(f)[0]: f for f in img_files}
    mask_stems = {os.path.splitext(f)[0]: f for f in mask_files}
    common = sorted(set(img_stems.keys()) & set(mask_stems.keys()))

    if len(common) == 0:
        print("[ERROR] No matching image-mask pairs found.")
        sys.exit(1)

    print(f"[Dataset] Loading {len(common)} image-mask pairs...")
    images, masks = [], []

    for stem in tqdm(common, desc="Loading"):
        try:
            img  = Image.open(os.path.join(img_dir,  img_stems[stem])).convert("RGB")
            mask = Image.open(os.path.join(mask_dir, mask_stems[stem])).convert("L")

            img  = img.resize(img_size, Image.BILINEAR)
            mask = mask.resize(img_size, Image.NEAREST)

            img_arr  = np.array(img).astype(np.float32)  / 255.0
            mask_arr = np.array(mask).astype(np.float32) / 255.0
            mask_arr = (mask_arr > 0.5).astype(np.float32)
            mask_arr = np.expand_dims(mask_arr, axis=-1)  # (H, W, 1)

            images.append(img_arr)
            masks.append(mask_arr)
        except Exception as e:
            print(f"\n[WARNING] Skipping {stem}: {e}")

    return np.array(images), np.array(masks)


# ─── Training ─────────────────────────────────────────────────────────────────
def train():
    import tensorflow as tf
    import keras
    from sklearn.model_selection import train_test_split

    print(f"\n{'='*60}")
    print("  LeafTrack-SG – U-Net Segmentation Training")
    print(f"{'='*60}\n")

    # Verify data
    if (not os.path.exists(config.SEG_IMAGES_DIR) or
            not os.path.exists(config.SEG_MASKS_DIR)):
        print("[ERROR] Segmentation data not found.")
        print("Run: python training/prepare_segmentation_masks.py --approach b")
        sys.exit(1)

    img_count = len([f for f in os.listdir(config.SEG_IMAGES_DIR)
                     if f.lower().endswith((".jpg", ".jpeg", ".png"))])
    if img_count < 10:
        print(f"[ERROR] Only {img_count} images found. Need at least 10.")
        print("Run: python training/prepare_segmentation_masks.py --approach b")
        sys.exit(1)

    # Load data
    H, W = config.SEG_IMAGE_SIZE
    X, y = load_dataset(config.SEG_IMAGES_DIR, config.SEG_MASKS_DIR, (H, W))
    print(f"[Training] X shape: {X.shape}, y shape: {y.shape}")

    # Split
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.15, random_state=42
    )
    print(f"[Training] Train: {len(X_train)} | Val: {len(X_val)}")

    # Build model
    model = build_unet(input_shape=(H, W, 3), num_classes=1)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss=combined_loss,
        metrics=[dice_coefficient, iou_metric],
    )
    model.summary()

    # Callbacks
    os.makedirs(config.SEGMENTATION_MODEL_DIR, exist_ok=True)
    callbacks = [
        keras.callbacks.ModelCheckpoint(
            config.SEGMENTATION_MODEL_PATH,
            save_best_only=True,
            monitor="val_dice_coefficient",
            mode="max",
            verbose=1,
        ),
        keras.callbacks.EarlyStopping(
            patience=12, restore_best_weights=True, verbose=1
        ),
        keras.callbacks.ReduceLROnPlateau(
            factor=0.3, patience=6, verbose=1
        ),
    ]

    # Data augmentation via tf.data
    def augment(img, mask):
        # Random flip
        if tf.random.uniform(()) > 0.5:
            img  = tf.image.flip_left_right(img)
            mask = tf.image.flip_left_right(mask)
        if tf.random.uniform(()) > 0.5:
            img  = tf.image.flip_up_down(img)
            mask = tf.image.flip_up_down(mask)
        # Random brightness/contrast on image only
        img = tf.image.random_brightness(img, 0.15)
        img = tf.image.random_contrast(img, 0.85, 1.15)
        img = tf.clip_by_value(img, 0.0, 1.0)
        return img, mask

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = (
        tf.data.Dataset.from_tensor_slices((X_train, y_train))
        .shuffle(len(X_train), seed=42)
        .map(augment, num_parallel_calls=AUTOTUNE)
        .batch(config.SEG_BATCH_SIZE)
        .prefetch(AUTOTUNE)
    )
    val_ds = (
        tf.data.Dataset.from_tensor_slices((X_val, y_val))
        .batch(config.SEG_BATCH_SIZE)
        .prefetch(AUTOTUNE)
    )

    # Train
    print("\n[Training] Starting U-Net training...")
    history = model.fit(
        train_ds,
        epochs=config.SEG_EPOCHS,
        validation_data=val_ds,
        callbacks=callbacks,
    )

    # Final save
    model.save(config.SEGMENTATION_MODEL_PATH)
    print(f"\n[Training] U-Net model saved to: {config.SEGMENTATION_MODEL_PATH}")
    print("[Training] DONE.")
    print("\nNext: python training/evaluate_segmentation.py")


if __name__ == "__main__":
    train()
