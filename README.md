# LeafTrack-SG

## AI-Based Crop Disease Detection, Infected Area Segmentation and Severity Assessment System

LeafTrack-SG is a full-stack AI web application for crop disease diagnosis.

### Features
- Multi-crop disease detection (39 disease classes across 14 crop species)
- EfficientNetB0 disease classifier
- U-Net infected-area segmentation
- Disease severity assessment (Low / Moderate / High)
- Grad-CAM explainability heatmaps
- Crop-specific treatment and prevention recommendations
- Downloadable PDF diagnosis reports
- Disease progression monitoring
- User authentication and history tracking

### Supported Crops
Apple, Blueberry, Cherry, Corn/Maize, Grape, Orange, Peach, Pepper Bell,
Potato, Raspberry, Soybean, Squash, Strawberry, Tomato

### Tech Stack
- **Backend**: Python Flask
- **AI/ML**: TensorFlow/Keras, EfficientNetB0, U-Net, Grad-CAM
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Database**: SQLite
- **PDF Reports**: ReportLab

### Installation
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open: http://localhost:5000

### Dataset
PlantVillage (54,000+ images, 38 disease classes)
Download: https://data.mendeley.com/datasets/tywbtsjrjv/1

### Note
Trained model weights (.keras files) and the PlantVillage dataset are not
included in this repository due to file size limits. See README for setup.

---
Final Year AIML Project - LeafTrack-SG
