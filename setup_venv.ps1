<#
.SYNOPSIS
    LeafTrack-SG Environment Setup Script
    Handles Python 3.14 / TensorFlow compatibility.
#>

$ProjectDir = $PSScriptRoot
Write-Host ""
Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║          LeafTrack-SG Environment Setup                  ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""

# ── Check Python version ───────────────────────────────────────────
$pyVersionStr = python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>&1
Write-Host "[1] Python version: $pyVersionStr" -ForegroundColor Cyan

if ($pyVersionStr -eq "3.14") {
    Write-Host ""
    Write-Host "⚠  WARNING: Python 3.14 detected." -ForegroundColor Yellow
    Write-Host "   TensorFlow officially supports Python 3.9–3.13." -ForegroundColor Yellow
    Write-Host "   We will attempt to install tensorflow anyway." -ForegroundColor Yellow
    Write-Host "   If it fails, download Python 3.12 from:" -ForegroundColor Yellow
    Write-Host "   https://www.python.org/downloads/release/python-3121/" -ForegroundColor Yellow
    Write-Host ""
}

# ── Create virtual environment ─────────────────────────────────────
Write-Host "[2] Creating virtual environment..." -ForegroundColor Cyan
$venvPath = Join-Path $ProjectDir "venv"
if (-Not (Test-Path $venvPath)) {
    python -m venv $venvPath
    Write-Host "   Created: $venvPath" -ForegroundColor Gray
} else {
    Write-Host "   Already exists: $venvPath" -ForegroundColor Gray
}

$pipExe = Join-Path $venvPath "Scripts\python.exe"

# ── Upgrade pip ────────────────────────────────────────────────────
Write-Host "[3] Upgrading pip..." -ForegroundColor Cyan
& $pipExe -m pip install --upgrade pip --quiet

# ── Install core packages (excluding TensorFlow first) ─────────────
Write-Host "[4] Installing core dependencies..." -ForegroundColor Cyan
& $pipExe -m pip install Flask Flask-CORS Werkzeug --quiet
& $pipExe -m pip install numpy Pillow opencv-python scipy --quiet
& $pipExe -m pip install scikit-learn matplotlib seaborn tqdm --quiet
& $pipExe -m pip install reportlab requests gdown pytest --quiet
& $pipExe -m pip install pandas --quiet
Write-Host "   Core packages installed." -ForegroundColor Gray

# ── Try to install TensorFlow ──────────────────────────────────────
Write-Host "[5] Installing TensorFlow..." -ForegroundColor Cyan
$tfResult = & $pipExe -m pip install tensorflow==2.17.0 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✓ TensorFlow 2.17.0 installed successfully." -ForegroundColor Green
} else {
    Write-Host "   ✗ TensorFlow 2.17.0 failed. Trying tensorflow-cpu..." -ForegroundColor Yellow
    $tfResult2 = & $pipExe -m pip install tensorflow-cpu 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   ✓ tensorflow-cpu installed." -ForegroundColor Green
    } else {
        Write-Host "   ✗ TensorFlow installation failed." -ForegroundColor Red
        Write-Host "   The website will run but AI inference will not work." -ForegroundColor Red
        Write-Host "   Try installing Python 3.12 and re-running this script." -ForegroundColor Red
    }
}

# ── Verify TensorFlow import ───────────────────────────────────────
Write-Host "[6] Verifying TensorFlow import..." -ForegroundColor Cyan
$tfCheck = & $pipExe -c "import tensorflow as tf; print(tf.__version__)" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✓ TensorFlow $tfCheck is importable." -ForegroundColor Green
} else {
    Write-Host "   ✗ TensorFlow import failed: $tfCheck" -ForegroundColor Red
}

# ── Create directories ─────────────────────────────────────────────
Write-Host "[7] Creating directories..." -ForegroundColor Cyan
$dirs = @(
    "data\plantvillage", "data\plantdoc",
    "data\segmentation\images", "data\segmentation\masks",
    "models\classifier", "models\segmentation",
    "uploads", "reports"
)
foreach ($d in $dirs) {
    New-Item -ItemType Directory -Path (Join-Path $ProjectDir $d) -Force | Out-Null
}
Write-Host "   Directories created." -ForegroundColor Gray

# ── Done ───────────────────────────────────────────────────────────
Write-Host ""
Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  Setup Complete!                                          ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "NEXT STEPS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "  1. Activate virtual environment:" -ForegroundColor White
Write-Host "     .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host ""
Write-Host "  2. Download PlantVillage dataset (see README.md)" -ForegroundColor White
Write-Host ""
Write-Host "  3. Train classifier:" -ForegroundColor White
Write-Host "     python training\train_classifier.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "  4. Generate segmentation masks:" -ForegroundColor White
Write-Host "     python training\prepare_segmentation_masks.py --approach b" -ForegroundColor Cyan
Write-Host ""
Write-Host "  5. Train segmentation model:" -ForegroundColor White
Write-Host "     python training\train_segmentation.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "  6. Run the website:" -ForegroundColor White
Write-Host "     python app.py" -ForegroundColor Cyan
Write-Host "     Open: http://localhost:5000" -ForegroundColor Green
Write-Host ""
