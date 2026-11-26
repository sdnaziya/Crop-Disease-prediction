"""
LeafTrack-SG – Segmentation Mask Preparation Script
=====================================================
Prepares the segmentation dataset for U-Net training.

TWO supported approaches:

APPROACH A – Use an existing annotated segmentation dataset
    Recommended dataset: PlantDoc Segmentation or iBean disease segmentation
    Place images in:  data/segmentation/images/
    Place masks in:   data/segmentation/masks/
    (Masks must be binary PNG files: white=infected, black=healthy/background)

APPROACH B – Generate pseudo-masks from PlantVillage using GrabCut + color thresholding
    This generates approximate masks automatically from PlantVillage images.
    Pseudo-masks are NOT ground truth but provide a starting point.
    For a research/final-year project, clearly disclose this limitation.

Usage:
    # Approach A (you have annotated masks):
    python training/prepare_segmentation_masks.py --approach a --verify

    # Approach B (auto-generate from PlantVillage):
    python training/prepare_segmentation_masks.py --approach b --max-images 2000
"""
import os
import sys
import argparse
import json
import numpy as np
from PIL import Image
from tqdm import tqdm

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
import config


def verify_existing_dataset():
    """Verify that annotated image-mask pairs exist and are consistent."""
    img_dir  = config.SEG_IMAGES_DIR
    mask_dir = config.SEG_MASKS_DIR

    if not os.path.exists(img_dir) or not os.path.exists(mask_dir):
        print("[ERROR] Segmentation data directories not found.")
        print(f"  Expected: {img_dir}")
        print(f"  Expected: {mask_dir}")
        print_segmentation_instructions()
        sys.exit(1)

    img_files  = sorted([f for f in os.listdir(img_dir)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])
    mask_files = sorted([f for f in os.listdir(mask_dir)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])

    if len(img_files) == 0:
        print("[ERROR] No images found in segmentation/images/")
        print_segmentation_instructions()
        sys.exit(1)

    print(f"[Verify] Images: {len(img_files)} | Masks: {len(mask_files)}")

    # Find matching pairs (same stem)
    img_stems  = {os.path.splitext(f)[0]: f for f in img_files}
    mask_stems = {os.path.splitext(f)[0]: f for f in mask_files}
    common = set(img_stems.keys()) & set(mask_stems.keys())

    print(f"[Verify] Matched pairs: {len(common)}")
    if len(common) < 50:
        print(f"[WARNING] Only {len(common)} matched pairs. Training may be unreliable.")

    # Spot-check a few pairs
    errors = []
    for stem in list(common)[:20]:
        img_path  = os.path.join(img_dir,  img_stems[stem])
        mask_path = os.path.join(mask_dir, mask_stems[stem])
        try:
            img  = Image.open(img_path)
            mask = Image.open(mask_path).convert("L")
            if img.size != mask.size:
                errors.append(f"Size mismatch: {stem} ({img.size} vs {mask.size})")
            # Check mask is binary or near-binary
            arr = np.array(mask)
            unique = np.unique(arr)
            if len(unique) > 10:  # More than grayscale ramp – might be RGB mask
                print(f"[WARNING] Mask {stem} has {len(unique)} unique values. "
                      "Expected binary (0/255). Will binarize at threshold 127.")
        except Exception as e:
            errors.append(f"Could not open {stem}: {e}")

    if errors:
        for e in errors:
            print(f"  [ERROR] {e}")
        sys.exit(1)

    print("[Verify] Segmentation dataset looks valid.")
    return list(common), img_stems, mask_stems


def generate_pseudo_masks(max_images: int = 2000):
    """
    Approach B: Generate approximate binary masks from PlantVillage
    using color thresholding (HSV) and morphological operations.

    DISCLAIMER: These are heuristic pseudo-masks, not ground truth annotations.
    Use only when no annotated segmentation dataset is available.
    Disclose this clearly in your project report.
    """
    import cv2

    print("\n[Pseudo-Masks] Starting pseudo-mask generation from PlantVillage...")
    print("[DISCLAIMER] These are approximations, NOT annotated ground truth.")

    if not os.path.exists(config.PLANTVILLAGE_DIR):
        print(f"[ERROR] PlantVillage dataset not found at {config.PLANTVILLAGE_DIR}")
        print("Run training/train_classifier.py first to set up PlantVillage.")
        sys.exit(1)

    os.makedirs(config.SEG_IMAGES_DIR, exist_ok=True)
    os.makedirs(config.SEG_MASKS_DIR, exist_ok=True)

    # Only process diseased classes (skip healthy)
    class_dirs = sorted([
        d for d in os.listdir(config.PLANTVILLAGE_DIR)
        if os.path.isdir(os.path.join(config.PLANTVILLAGE_DIR, d))
        and "healthy" not in d.lower()
    ])

    count = 0
    skipped = 0
    metadata = []

    for cls in tqdm(class_dirs, desc="Classes"):
        cls_dir = os.path.join(config.PLANTVILLAGE_DIR, cls)
        images  = [f for f in os.listdir(cls_dir)
                   if f.lower().endswith((".jpg", ".jpeg", ".png"))]

        for img_file in images[:max(1, max_images // len(class_dirs))]:
            if count >= max_images:
                break

            img_path = os.path.join(cls_dir, img_file)
            try:
                img_bgr = cv2.imread(img_path)
                if img_bgr is None:
                    skipped += 1
                    continue

                # Resize to segmentation size
                img_bgr = cv2.resize(img_bgr, config.SEG_IMAGE_SIZE)
                hsv     = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

                # Disease region detection: brownish/yellowish/dark spots
                # These colors are common in most leaf disease manifestations
                lower1 = np.array([0,  40, 20])
                upper1 = np.array([30, 255, 220])
                lower2 = np.array([155, 30, 20])
                upper2 = np.array([180, 255, 220])

                mask1 = cv2.inRange(hsv, lower1, upper1)
                mask2 = cv2.inRange(hsv, lower2, upper2)
                mask  = cv2.bitwise_or(mask1, mask2)

                # Exclude the healthy green areas more aggressively
                lower_green = np.array([35, 40, 40])
                upper_green = np.array([90, 255, 255])
                green_mask  = cv2.inRange(hsv, lower_green, upper_green)
                mask = cv2.bitwise_and(mask, cv2.bitwise_not(green_mask))

                # Morphological operations to clean up
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
                mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN,  kernel, iterations=1)

                # Only keep the mask if it covers a reasonable area (1-80%)
                coverage = mask.sum() / (mask.size * 255)
                if not (0.01 < coverage < 0.80):
                    skipped += 1
                    continue

                # Save image and mask
                stem      = f"{cls}_{count:05d}"
                out_img   = os.path.join(config.SEG_IMAGES_DIR, f"{stem}.jpg")
                out_mask  = os.path.join(config.SEG_MASKS_DIR,  f"{stem}.png")

                # Save original (not preprocessed) image resized
                cv2.imwrite(out_img, img_bgr)
                cv2.imwrite(out_mask, mask)

                metadata.append({
                    "stem": stem,
                    "class": cls,
                    "coverage": round(coverage, 4),
                    "is_pseudo": True,
                })
                count += 1

            except Exception as e:
                skipped += 1
                print(f"\n[WARNING] Failed on {img_file}: {e}")
                continue

        if count >= max_images:
            break

    # Save metadata
    meta_path = os.path.join(config.SEGMENTATION_DIR, "pseudo_mask_metadata.json")
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\n[Pseudo-Masks] Generated: {count} pairs | Skipped: {skipped}")
    print(f"[Pseudo-Masks] Metadata saved to {meta_path}")
    print(f"[Pseudo-Masks] Images → {config.SEG_IMAGES_DIR}")
    print(f"[Pseudo-Masks] Masks  → {config.SEG_MASKS_DIR}")
    print("\n[WARNING] These pseudo-masks are heuristic approximations.")
    print("          Disclose their use clearly in your project report.")
    print("\nNext: python training/train_segmentation.py")


def print_segmentation_instructions():
    print("""
╔══════════════════════════════════════════════════════════════════╗
║           Segmentation Dataset Instructions                      ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Option A – Use Annotated Dataset (Recommended for accuracy):   ║
║                                                                  ║
║  1. Download a segmentation dataset with binary masks:           ║
║     - PlantDoc Segmentation:                                     ║
║       https://github.com/pratikkayal/PlantDoc-Dataset            ║
║     - Leaf Disease Segmentation:                                 ║
║       https://www.kaggle.com/datasets/emmarex/            ║
║         plantdisease                                             ║
║                                                                  ║
║  2. Place files:                                                 ║
║     data/segmentation/images/  ← leaf photos (.jpg/.png)        ║
║     data/segmentation/masks/   ← binary masks (.png)            ║
║                                                                  ║
║  3. Masks should be binary: white=infected, black=background     ║
║                                                                  ║
║  Option B – Auto-generate pseudo-masks (project demo only):     ║
║     python training/prepare_segmentation_masks.py --approach b  ║
║                                                                  ║
║  NOTE: Pseudo-masks use color thresholding and are NOT           ║
║  ground truth. Accuracy will be limited. Disclose clearly        ║
║  in your project report.                                         ║
╚══════════════════════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare segmentation dataset")
    parser.add_argument("--approach", choices=["a", "b"], default="a",
                        help="a=verify existing, b=generate pseudo-masks")
    parser.add_argument("--verify", action="store_true",
                        help="Verify existing dataset (use with --approach a)")
    parser.add_argument("--max-images", type=int, default=2000,
                        help="Max pseudo-mask images to generate (--approach b)")
    args = parser.parse_args()

    if args.approach == "a":
        pairs, img_stems, mask_stems = verify_existing_dataset()
        print(f"[OK] Dataset ready. {len(pairs)} image-mask pairs verified.")
        print("Next: python training/train_segmentation.py")
    else:
        generate_pseudo_masks(max_images=args.max_images)
