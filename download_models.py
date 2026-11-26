"""
Auto-download trained models from Google Drive if not present.
Called automatically when the app starts on Render/cloud.
"""
import os
import sys

# Model file IDs on Google Drive
MODELS = {
    "models/classifier/efficientnet_classifier.keras": "1-W8n6OkSn2lIs0KnM2YCgaQrt2mHPOTF",
}


def download_models():
    """Download missing model files from Google Drive."""
    try:
        import gdown
    except ImportError:
        os.system(f"{sys.executable} -m pip install gdown --quiet")
        import gdown

    for model_path, file_id in MODELS.items():
        if os.path.exists(model_path):
            size_mb = os.path.getsize(model_path) / 1024 / 1024
            if size_mb > 1:
                print(f"[Models] {model_path} already exists ({size_mb:.1f} MB)")
                continue

        print(f"[Models] Downloading {model_path} from Google Drive...")
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        try:
            gdown.download(id=file_id, output=model_path, quiet=False)
            if os.path.exists(model_path):
                size_mb = os.path.getsize(model_path) / 1024 / 1024
                print(f"[Models] Downloaded: {model_path} ({size_mb:.1f} MB)")
            else:
                print(f"[Models] Download failed: {model_path}")
        except Exception as e:
            print(f"[Models] Error downloading {model_path}: {e}")


if __name__ == "__main__":
    download_models()
