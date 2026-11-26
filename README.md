<<<<<<< HEAD
# LeafTrack-SG
## AI-Based Crop Disease Detection, Infected Area Segmentation & Severity Assessment System

---

## Project Overview

LeafTrack-SG is a full-stack AI web application for crop disease diagnosis. Upload a leaf photograph to receive:

- Crop identification
- Disease classification (38+ classes across 14 crops)
- Prediction confidence
- Pixel-level infection segmentation (U-Net)
- Infection percentage and severity level (Low / Moderate / High)
- Grad-CAM explainability heatmap
- Disease symptoms and treatment recommendations
- Downloadable PDF diagnosis report

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Chart.js |
| Backend | Python Flask |
| Classifier | EfficientNetB0 (TensorFlow/Keras) |
| Segmentation | U-Net (custom, TensorFlow/Keras) |
| Explainability | Grad-CAM |
| Database | SQLite |
| PDF Reports | ReportLab |

---

## Setup Instructions

### Step 1 – Environment Setup

> **Important:** Python 3.11 or 3.12 is recommended.
> TensorFlow 2.17 may not fully support Python 3.14.
> If you only have Python 3.14, try `pip install tensorflow` and check for errors.

```powershell
# Navigate to project directory
cd "c:\Users\AQSA\crop disease\LeafTrack-SG"

# Create a virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

If you get an error about TensorFlow, try:
```powershell
pip install tensorflow-cpu
```

---

### Step 2 – Dataset Download (PlantVillage)

**Option A – Kaggle (Recommended):**

1. Create a Kaggle account at kaggle.com
2. Go to Account → API → Create New Token → download `kaggle.json`
3. Place `kaggle.json` in `C:\Users\<your-username>\.kaggle\`
4. Run:
```powershell
pip install kaggle
kaggle datasets download -d abdallahalidev/plantvillage-dataset
# Unzip to data/plantvillage/
```

**Option B – Manual Download:**
- Visit: https://data.mendeley.com/datasets/tywbtsjrjv/1
- Download and extract to `data/plantvillage/`

**Expected structure:**
```
data/plantvillage/
    Apple___Apple_scab/
        image001.jpg
        image002.jpg
    Apple___healthy/
    Tomato___Early_blight/
    ...  (38 total class folders)
```

---

### Step 3 – Train the Classifier

```powershell
python training/train_classifier.py
```

**Expected output:**
- `models/classifier/efficientnet_classifier.keras`
- `models/classifier/class_names.json`
- Training takes ~1-3 hours on CPU; ~20-40 minutes on GPU

---

### Step 4 – Prepare Segmentation Dataset

**Option A – If you have annotated masks:**
Place images in `data/segmentation/images/` and masks in `data/segmentation/masks/`, then run:
```powershell
python training/prepare_segmentation_masks.py --approach a --verify
```

**Option B – Auto-generate pseudo-masks (project demo):**
```powershell
python training/prepare_segmentation_masks.py --approach b --max-images 2000
```
⚠️ Note: Pseudo-masks are heuristic approximations, not ground truth. Disclose this in your report.

---

### Step 5 – Train the Segmentation Model

```powershell
python training/train_segmentation.py
```

**Expected output:**
- `models/segmentation/unet_model.keras`

---

### Step 6 – Evaluate Models (Optional)

```powershell
python training/evaluate_classifier.py
python training/evaluate_segmentation.py
```

---

### Step 7 – Run the Website

```powershell
python app.py
```

Open your browser at: **http://localhost:5000**

---

## Project Folder Structure

```
LeafTrack-SG/
├── app.py                    ← Flask application entry point
├── config.py                 ← Central configuration
├── requirements.txt
├── README.md
├── data/
│   ├── plantvillage/         ← PlantVillage dataset
│   ├── plantdoc/             ← PlantDoc validation dataset
│   └── segmentation/
│       ├── images/           ← Segmentation images
│       └── masks/            ← Binary segmentation masks
├── models/
│   ├── classifier/
│   │   ├── efficientnet_classifier.keras
│   │   └── class_names.json
│   └── segmentation/
│       └── unet_model.keras
├── training/
│   ├── train_classifier.py
│   ├── prepare_segmentation_masks.py
│   ├── train_segmentation.py
│   ├── evaluate_classifier.py
│   └── evaluate_segmentation.py
├── services/
│   ├── prediction.py         ← Main AI pipeline
│   ├── segmentation.py       ← U-Net inference
│   ├── severity.py           ← Severity calculation
│   ├── explainability.py     ← Grad-CAM
│   ├── recommendations.py    ← Disease advice
│   └── report_generator.py  ← PDF report
├── routes/
│   ├── prediction_routes.py  ← /api/predict, /api/segment, /api/explain
│   └── history_routes.py     ← /api/history, /api/diseases, /api/stats
├── database/
│   └── db.py                 ← SQLite operations
├── templates/                ← HTML pages
├── static/
│   ├── css/main.css          ← Premium design
│   └── js/                   ← Frontend logic
├── uploads/                  ← Temporary uploaded images
└── reports/                  ← Generated PDF reports
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/predict` | Full prediction pipeline |
| POST | `/api/segment` | Segmentation only |
| POST | `/api/explain` | Grad-CAM only |
| GET | `/api/history` | Prediction history |
| GET | `/api/stats` | Dashboard statistics |
| GET | `/api/diseases` | Disease library |
| POST | `/api/generate_report` | Generate PDF report |
| GET | `/api/health` | Server and model status |

---

## Important Notes

1. **Models must be trained before the website can produce real predictions.**
   The app will display a warning if models are not found.

2. **Never hardcode predictions.** All results come from real AI inference.

3. **Severity assessment** is based on pixel-level image analysis — it is an estimate, not a confirmed field diagnosis.

4. **Pseudo-masks** (if used) are heuristic approximations. Disclose this clearly in your project report.

5. **GPU acceleration** significantly speeds up training but is not required. The app runs on CPU.

---

## Disclaimer

LeafTrack-SG is an AI-based decision-support tool for educational and research purposes.
Always consult a certified agronomist for critical crop management decisions.
=======
# Leaftrach-sg
>>>>>>> 9232b608a5a0a8c27f46affe0d90916b4dbcf9b5
