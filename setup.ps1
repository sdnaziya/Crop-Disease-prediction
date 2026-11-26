# LeafTrack-SG Setup Script for Windows PowerShell
# Run this once to create the virtual environment and install dependencies.

Write-Host "========================================" -ForegroundColor Green
Write-Host " LeafTrack-SG Setup" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

$ProjectDir = $PSScriptRoot

# Check Python
Write-Host "`n[1] Checking Python..." -ForegroundColor Cyan
$pyVersion = python --version 2>&1
Write-Host "    Found: $pyVersion"

# Create virtual environment
Write-Host "`n[2] Creating virtual environment..." -ForegroundColor Cyan
if (-Not (Test-Path "$ProjectDir\venv")) {
    python -m venv "$ProjectDir\venv"
    Write-Host "    Virtual environment created."
} else {
    Write-Host "    Virtual environment already exists."
}

# Activate and install
Write-Host "`n[3] Installing dependencies..." -ForegroundColor Cyan
& "$ProjectDir\venv\Scripts\python.exe" -m pip install --upgrade pip
& "$ProjectDir\venv\Scripts\python.exe" -m pip install -r "$ProjectDir\requirements.txt"

Write-Host "`n[4] Creating required directories..." -ForegroundColor Cyan
$dirs = @("data\plantvillage", "data\plantdoc", "data\segmentation\images",
          "data\segmentation\masks", "models\classifier", "models\segmentation",
          "uploads", "reports")
foreach ($d in $dirs) {
    New-Item -ItemType Directory -Path "$ProjectDir\$d" -Force | Out-Null
}
Write-Host "    Directories OK."

Write-Host "`n========================================" -ForegroundColor Green
Write-Host " Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Activate the venv:"
Write-Host "     .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host ""
Write-Host "  2. Download the PlantVillage dataset (see README.md)"
Write-Host ""
Write-Host "  3. Train the classifier:"
Write-Host "     python training\train_classifier.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "  4. Generate segmentation masks:"
Write-Host "     python training\prepare_segmentation_masks.py --approach b" -ForegroundColor Cyan
Write-Host ""
Write-Host "  5. Train the U-Net segmentation model:"
Write-Host "     python training\train_segmentation.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "  6. Run the website:"
Write-Host "     python app.py" -ForegroundColor Cyan
Write-Host "     Then open: http://localhost:5000" -ForegroundColor Green
