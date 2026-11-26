"""
LeafTrack-SG – Retrain Launcher
=================================
Retrains the multi-crop disease classifier using ALL class folders
found in data/plantvillage/ — automatically picks up new species.

Usage:
    venv\\Scripts\\python.exe retrain.py            ← full training (run overnight)
    venv\\Scripts\\python.exe retrain.py --fast      ← 5 epochs (pipeline test)
    venv\\Scripts\\python.exe retrain.py --check     ← check dataset, no training

Workflow:
    1. Download more images:
       venv\\Scripts\\python.exe get_full_dataset.py

    2. Retrain on all available classes:
       venv\\Scripts\\python.exe retrain.py

    3. Start the website:
       venv\\Scripts\\python.exe app.py
       Open: http://localhost:5000
"""
import os, sys, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config


def _count_dataset(pv):
    """Return (classes_list, total_images, crop_summary)."""
    classes = sorted([
        d for d in os.listdir(pv)
        if os.path.isdir(os.path.join(pv, d))
    ])
    total  = 0
    crops  = {}
    valid  = []
    for cls in classes:
        n = len([f for f in os.listdir(os.path.join(pv, cls))
                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        if n < 10:
            continue          # skip empty / near-empty folders
        valid.append(cls)
        total += n
        # Determine crop name
        if "___" in cls:
            crop = cls.split("___")[0]
        else:
            crop = cls.split("_")[0]
        crops.setdefault(crop, []).append((cls, n))
    return valid, total, crops


def main():
    parser = argparse.ArgumentParser(description="LeafTrack-SG Retrain")
    parser.add_argument("--fast",  action="store_true",
                        help="5 epochs only — pipeline test, not production quality")
    parser.add_argument("--check", action="store_true",
                        help="Check dataset only, do not train")
    args = parser.parse_args()

    pv = config.PLANTVILLAGE_DIR
    if not os.path.isdir(pv):
        print(f"\n[ERROR] Dataset folder not found: {pv}")
        print("\nDownload PlantVillage first:")
        print("  venv\\Scripts\\python.exe get_full_dataset.py")
        sys.exit(1)

    valid_classes, total, crops = _count_dataset(pv)

    print(f"\n{'='*60}")
    print("  LeafTrack-SG Dataset Summary")
    print(f"{'='*60}")
    print(f"  Location      : {pv}")
    print(f"  Valid classes : {len(valid_classes)}")
    print(f"  Total images  : {total}")
    print(f"  Crop species  : {len(crops)}")
    print()

    for crop, entries in sorted(crops.items()):
        ct = sum(n for _, n in entries)
        print(f"  {crop}  ({ct} images, {len(entries)} classes):")
        for cls, n in sorted(entries):
            print(f"    [{n:>5}]  {cls}")

    if len(valid_classes) < 3:
        print("\n[ERROR] Need at least 3 valid classes to train.")
        print("Run:  venv\\Scripts\\python.exe get_full_dataset.py")
        sys.exit(1)

    if args.check:
        print("\nDataset check complete. Run without --check to start training.")
        print("\nIf you want MORE crop species, download the full dataset first:")
        print("  venv\\Scripts\\python.exe get_full_dataset.py")
        return

    if args.fast:
        print("\n[FAST MODE] 5 epochs only — not production quality.")
        config.EPOCHS = 5

    print(f"\nTraining configuration:")
    print(f"  LEARNING_RATE = {config.LEARNING_RATE}")
    print(f"  EPOCHS        = {config.EPOCHS}")
    print(f"  BATCH_SIZE    = {config.BATCH_SIZE}")
    print(f"  Output model  = {config.CLASSIFIER_MODEL_PATH}")
    print(f"  Output labels = {config.CLASS_NAMES_PATH}")
    print()

    if os.path.exists(config.CLASSIFIER_MODEL_PATH):
        mb = os.path.getsize(config.CLASSIFIER_MODEL_PATH) / 1024 / 1024
        print(f"[Note] Existing model ({mb:.1f} MB) will be overwritten.")

    from training.train_classifier import train
    train()

    # ── Verify outputs ────────────────────────────────────────────
    model_ok   = os.path.exists(config.CLASSIFIER_MODEL_PATH)
    classes_ok = os.path.exists(config.CLASS_NAMES_PATH)

    print(f"\n{'='*60}")
    print("  RETRAIN RESULT")
    print(f"{'='*60}")
    print(f"  {'✓' if model_ok   else '✗'} {config.CLASSIFIER_MODEL_PATH}")
    print(f"  {'✓' if classes_ok else '✗'} {config.CLASS_NAMES_PATH}")

    if model_ok and classes_ok:
        mb = os.path.getsize(config.CLASSIFIER_MODEL_PATH) / 1024 / 1024
        with open(config.CLASS_NAMES_PATH, encoding="utf-8") as f:
            names = json.load(f)
        print(f"\n  Model size    : {mb:.1f} MB")
        print(f"  Classes saved : {len(names)}")
        print(f"\n  Supported plant species after retraining:")
        crops_trained = {}
        for cls in names:
            crop = cls.split("___")[0] if "___" in cls else cls.split("_")[0]
            crops_trained.setdefault(crop, []).append(cls)
        for crop, classes in sorted(crops_trained.items()):
            print(f"    {crop}  ({len(classes)} disease classes)")

        print(f"\n  Next steps:")
        print(f"    1. Evaluate : venv\\Scripts\\python.exe training\\evaluate_classifier.py")
        print(f"    2. Website  : venv\\Scripts\\python.exe app.py")
        print(f"    3. Open     : http://localhost:5000")
    else:
        print(f"\n  [ERROR] Training did not produce expected files.")
        print(f"  Check the training output above for error messages.")
        sys.exit(1)


if __name__ == "__main__":
    main()
