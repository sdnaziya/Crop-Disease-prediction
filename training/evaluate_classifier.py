"""
LeafTrack-SG – Classifier Evaluation Script
============================================
Evaluates the trained EfficientNetB0 classifier on the held-out test set.

Usage:
    python training/evaluate_classifier.py
"""
import os
import sys
import json
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
import config


def evaluate():
    import tensorflow as tf
    import keras
    from sklearn.metrics import (
        classification_report, confusion_matrix,
        roc_auc_score, roc_curve, accuracy_score,
        precision_score, recall_score, f1_score,
    )
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns

    print(f"\n{'='*60}")
    print("  LeafTrack-SG – Classifier Evaluation")
    print(f"{'='*60}\n")

    # ── Load model ────────────────────────────────────────────────────────────
    if not os.path.exists(config.CLASSIFIER_MODEL_PATH):
        print(f"[ERROR] Model not found: {config.CLASSIFIER_MODEL_PATH}")
        print("Please train the model first: python training/train_classifier.py")
        sys.exit(1)

    model = keras.models.load_model(config.CLASSIFIER_MODEL_PATH, compile=False)
    print("[Eval] Model loaded.")

    # ── Load class names ──────────────────────────────────────────────────────
    with open(config.CLASS_NAMES_PATH, "r") as f:
        class_names = json.load(f)
    num_classes = len(class_names)

    # ── Load test split ───────────────────────────────────────────────────────
    test_split_path = os.path.join(config.CLASSIFIER_DIR, "test_split.json")
    if not os.path.exists(test_split_path):
        print(f"[ERROR] Test split not found: {test_split_path}")
        print("Re-run training to regenerate the test split.")
        sys.exit(1)

    with open(test_split_path, "r") as f:
        test_data = json.load(f)
    test_paths  = test_data["paths"]
    test_labels = test_data["labels"]
    print(f"[Eval] Test set size: {len(test_paths)}")

    # ── Build test dataset ────────────────────────────────────────────────────
    H, W = config.IMAGE_SIZE

    def load_image(path, label):
        img = tf.io.read_file(path)
        img = tf.image.decode_image(img, channels=3, expand_animations=False)
        img = tf.image.resize(img, [H, W])
        img = tf.cast(img, tf.float32)
        # Must match training preprocessing exactly: EfficientNetB0 preprocess_input
        img = tf.keras.applications.efficientnet.preprocess_input(img)
        return img, label

    test_ds = (
        tf.data.Dataset.from_tensor_slices((test_paths, test_labels))
        .map(load_image, num_parallel_calls=tf.data.AUTOTUNE)
        .batch(config.BATCH_SIZE)
        .prefetch(tf.data.AUTOTUNE)
    )

    # ── Predict ───────────────────────────────────────────────────────────────
    print("[Eval] Running predictions...")
    all_probs  = model.predict(test_ds, verbose=1)
    all_preds  = np.argmax(all_probs, axis=1)
    all_labels = np.array(test_labels)

    # ── Metrics ───────────────────────────────────────────────────────────────
    acc  = accuracy_score(all_labels, all_preds)
    prec = precision_score(all_labels, all_preds, average="weighted", zero_division=0)
    rec  = recall_score(all_labels, all_preds, average="weighted",    zero_division=0)
    f1   = f1_score(all_labels, all_preds, average="weighted",        zero_division=0)

    print(f"\n{'─'*50}")
    print(f"  Overall Accuracy : {acc*100:.2f}%")
    print(f"  Precision        : {prec*100:.2f}%")
    print(f"  Recall           : {rec*100:.2f}%")
    print(f"  F1-Score         : {f1*100:.2f}%")
    print(f"{'─'*50}\n")

    print("Per-class Report:")
    print(classification_report(all_labels, all_preds,
                                 target_names=class_names, zero_division=0))

    # ── Confusion Matrix ──────────────────────────────────────────────────────
    cm = confusion_matrix(all_labels, all_preds)
    plt.figure(figsize=(max(10, num_classes // 2), max(8, num_classes // 2)))
    sns.heatmap(cm, annot=(num_classes <= 20), fmt="d",
                xticklabels=class_names if num_classes <= 20 else [],
                yticklabels=class_names if num_classes <= 20 else [],
                cmap="Blues")
    plt.title("Confusion Matrix – LeafTrack-SG Classifier")
    plt.ylabel("True Label")
    plt.xlabel("Predicted Label")
    plt.tight_layout()
    cm_path = os.path.join(config.CLASSIFIER_DIR, "confusion_matrix.png")
    plt.savefig(cm_path, dpi=150)
    plt.close()
    print(f"[Eval] Confusion matrix saved to {cm_path}")

    # ── ROC – AUC (macro, one-vs-rest) ───────────────────────────────────────
    try:
        from sklearn.preprocessing import label_binarize
        y_bin = label_binarize(all_labels, classes=list(range(num_classes)))
        auc = roc_auc_score(y_bin, all_probs, multi_class="ovr", average="macro")
        print(f"  Macro ROC-AUC    : {auc:.4f}")
    except Exception as e:
        print(f"  [WARNING] AUC calculation failed: {e}")

    # ── Save metrics JSON ─────────────────────────────────────────────────────
    metrics = {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
    }
    metrics_path = os.path.join(config.CLASSIFIER_DIR, "eval_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"[Eval] Metrics saved to {metrics_path}")
    print("\n[Eval] Evaluation complete.")


if __name__ == "__main__":
    evaluate()
