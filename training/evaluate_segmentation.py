"""
LeafTrack-SG – Segmentation Model Evaluation Script
====================================================
Evaluates the trained U-Net model on a held-out test set.

Usage:
    python training/evaluate_segmentation.py
"""
import os
import sys
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
import config


def evaluate():
    import tensorflow as tf
    import keras
    from sklearn.model_selection import train_test_split
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    from tqdm import tqdm

    print(f"\n{'='*60}")
    print("  LeafTrack-SG – U-Net Segmentation Evaluation")
    print(f"{'='*60}\n")

    # ── Load model ────────────────────────────────────────────────────────────
    if not os.path.exists(config.SEGMENTATION_MODEL_PATH):
        print(f"[ERROR] Segmentation model not found: {config.SEGMENTATION_MODEL_PATH}")
        print("Run: python training/train_segmentation.py")
        sys.exit(1)

    model = keras.models.load_model(
        config.SEGMENTATION_MODEL_PATH, compile=False
    )
    print("[Eval] Segmentation model loaded.")

    # ── Load dataset ──────────────────────────────────────────────────────────
    H, W = config.SEG_IMAGE_SIZE
    img_dir  = config.SEG_IMAGES_DIR
    mask_dir = config.SEG_MASKS_DIR

    img_files  = sorted([f for f in os.listdir(img_dir)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])
    mask_files = sorted([f for f in os.listdir(mask_dir)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])

    img_stems  = {os.path.splitext(f)[0]: f for f in img_files}
    mask_stems = {os.path.splitext(f)[0]: f for f in mask_files}
    common = sorted(set(img_stems.keys()) & set(mask_stems.keys()))

    # Use 20% as test set
    _, test_stems = train_test_split(common, test_size=0.20, random_state=42)
    print(f"[Eval] Test set: {len(test_stems)} samples")

    # ── Compute metrics ───────────────────────────────────────────────────────
    dice_scores, iou_scores = [], []
    sample_results = []

    for stem in tqdm(test_stems, desc="Evaluating"):
        img  = Image.open(os.path.join(img_dir,  img_stems[stem])).convert("RGB")
        mask = Image.open(os.path.join(mask_dir, mask_stems[stem])).convert("L")

        img  = img.resize((W, H), Image.BILINEAR)
        mask = mask.resize((W, H), Image.NEAREST)

        img_arr  = np.array(img).astype(np.float32)  / 255.0
        mask_arr = np.array(mask).astype(np.float32) / 255.0
        mask_arr = (mask_arr > 0.5).astype(np.float32)

        pred = model.predict(np.expand_dims(img_arr, 0), verbose=0)[0, :, :, 0]
        pred_bin = (pred > 0.5).astype(np.float32)

        # Dice
        intersection = (pred_bin * mask_arr).sum()
        dice = (2.0 * intersection + 1e-8) / (pred_bin.sum() + mask_arr.sum() + 1e-8)
        dice_scores.append(dice)

        # IoU
        union = pred_bin.sum() + mask_arr.sum() - intersection
        iou = (intersection + 1e-8) / (union + 1e-8)
        iou_scores.append(iou)

        sample_results.append((img_arr, mask_arr, pred_bin, dice, iou, stem))

    mean_dice = np.mean(dice_scores)
    mean_iou  = np.mean(iou_scores)

    print(f"\n{'─'*50}")
    print(f"  Mean Dice Coefficient : {mean_dice:.4f} ({mean_dice*100:.1f}%)")
    print(f"  Mean IoU              : {mean_iou:.4f} ({mean_iou*100:.1f}%)")
    print(f"{'─'*50}\n")

    # ── Visualize sample predictions ──────────────────────────────────────────
    n_samples = min(6, len(sample_results))
    fig, axes = plt.subplots(n_samples, 3, figsize=(12, 4 * n_samples))
    if n_samples == 1:
        axes = [axes]

    for i, (img, gt_mask, pred_mask, dice, iou, stem) in enumerate(
            sample_results[:n_samples]):
        axes[i][0].imshow(img)
        axes[i][0].set_title(f"Original\n{stem[:25]}")
        axes[i][0].axis("off")

        axes[i][1].imshow(gt_mask, cmap="Reds")
        axes[i][1].set_title("Ground Truth Mask")
        axes[i][1].axis("off")

        axes[i][2].imshow(pred_mask, cmap="Reds")
        axes[i][2].set_title(f"Predicted Mask\nDice={dice:.3f} IoU={iou:.3f}")
        axes[i][2].axis("off")

    plt.suptitle("U-Net Segmentation Evaluation Samples", fontsize=14)
    plt.tight_layout()
    vis_path = os.path.join(config.SEGMENTATION_MODEL_DIR, "seg_eval_samples.png")
    plt.savefig(vis_path, dpi=120)
    plt.close()
    print(f"[Eval] Sample visualization saved to {vis_path}")

    # ── Save metrics ──────────────────────────────────────────────────────────
    import json
    metrics = {
        "mean_dice_coefficient": round(float(mean_dice), 4),
        "mean_iou": round(float(mean_iou), 4),
        "num_test_samples": len(test_stems),
    }
    metrics_path = os.path.join(config.SEGMENTATION_MODEL_DIR, "seg_eval_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"[Eval] Metrics saved to {metrics_path}")
    print("\n[Eval] Segmentation evaluation complete.")


if __name__ == "__main__":
    evaluate()
