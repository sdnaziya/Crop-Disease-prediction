"""
Fix all git issues and push cleanly.
Run: venv\Scripts\python.exe fix_and_push.py
"""
import subprocess, os

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
OUT = []

def run(cmd, fatal=False):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    OUT.append(f"$ {cmd}\n{out}\n")
    print(f"\n$ {cmd}", flush=True)
    if out: print(out, flush=True)
    return out, r.returncode

def p(s=""): print(s, flush=True); OUT.append(str(s))

p("=" * 55)
p("LeafTrack-SG: Fix git and push")
p("=" * 55)

# ── STEP 1: Abort the stuck rebase ────────────────────────────────
p("\n[Step 1] Aborting stuck rebase...")
run("git rebase --abort")

# ── STEP 2: Verify we are on main ─────────────────────────────────
p("\n[Step 2] Checking out main branch...")
run("git checkout main")
out, _ = run("git branch")
p(f"  Current branch: {out}")

# ── STEP 3: Show current state ────────────────────────────────────
p("\n[Step 3] Current git status...")
run("git status")
run("git log --oneline -5")

# ── STEP 4: Resolve README conflict — keep our version ────────────
p("\n[Step 4] Resolving README conflict...")
readme_path = os.path.join(ROOT, "README.md")
our_readme = """# LeafTrack-SG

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
venv\\Scripts\\activate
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
"""
with open(readme_path, "w", encoding="utf-8") as f:
    f.write(our_readme)
p("  README.md written with our content.")

# ── STEP 5: Remove the 2 GB zip from index ────────────────────────
p("\n[Step 5] Removing large zip file from git index...")
run("git rm --cached plantvillage-dataset.zip --ignore-unmatch")

# Remove any other large files from index
for large_path in [
    "models/classifier/efficientnet_classifier.keras",
    "models/segmentation/unet_model.keras",
    "data",
    "venv",
]:
    run(f'git rm -r --cached "{large_path}" --ignore-unmatch')

# ── STEP 6: Update .gitignore ─────────────────────────────────────
p("\n[Step 6] Updating .gitignore...")
gitignore = """# Virtual environment
venv/
env/

# Python cache
__pycache__/
*.pyc
*.pyo

# Large zip and dataset files
*.zip
*.tar.gz
data/plantvillage/
data/plantdoc/
data/_tfds_cache/
data/segmentation/images/
data/segmentation/masks/

# Trained model weights (large binary files)
models/classifier/*.keras
models/segmentation/*.keras

# User uploads and generated reports
uploads/
reports/

# Database (auto-created on startup)
database/leaftrack.db
*.db

# Log and output files
*.log
training_history.csv
*_out.txt
*_err.txt

# OS / IDE files
.DS_Store
Thumbs.db
.vscode/
.idea/
*.swp
*.bak
*.tmp
"""
with open(".gitignore", "w", encoding="utf-8") as f:
    f.write(gitignore)
p("  .gitignore updated.")

# ── STEP 7: Stage everything ───────────────────────────────────────
p("\n[Step 7] Staging all project files...")
run("git add -A")
out, _ = run("git status --short")
lines = [l for l in out.splitlines() if l.strip()]
p(f"  Files staged: {len(lines)}")
for l in lines[:50]:
    p(f"    {l}")
if len(lines) > 50:
    p(f"    ... and {len(lines)-50} more")

# Check no large files remain
p("\n  Checking for large files in index (must be 0)...")
out2, _ = run("git ls-files")
still_large = []
for f in out2.splitlines():
    fp = os.path.join(ROOT, f)
    if os.path.exists(fp):
        mb = os.path.getsize(fp) / 1024 / 1024
        if mb > 90:
            still_large.append((mb, f))
            p(f"  LARGE: {mb:.0f} MB  {f}")
if not still_large:
    p("  OK - No files over 90 MB in index.")

# ── STEP 8: Commit ────────────────────────────────────────────────
p("\n[Step 8] Committing...")
out, code = run('git commit -m "LeafTrack-SG - Crop Disease Prediction System"')
if "nothing to commit" in out:
    p("  Nothing new to commit - all files already committed.")
else:
    p(f"  Committed (code {code})")

run("git log --oneline -5")

# ── STEP 9: Pull remote changes (merge README) ────────────────────
p("\n[Step 9] Pulling remote changes with merge strategy...")
out, code = run("git pull origin main --no-rebase --allow-unrelated-histories "
                '-m "Merge remote into local LeafTrack-SG"')
p(f"  Pull result (code {code})")

# If there's a merge conflict on README, resolve it
readme_path = os.path.join(ROOT, "README.md")
if os.path.exists(readme_path):
    with open(readme_path, encoding="utf-8") as f:
        content = f.read()
    if "<<<<<<" in content:
        p("  README conflict detected - resolving with our version...")
        # Remove conflict markers - keep everything between first >>> and end
        import re
        # Keep our version (between HEAD marker and ===== marker)
        clean = re.sub(r'<<<<<<< HEAD\n', '', content)
        clean = re.sub(r'\n=======.*', '', clean, flags=re.DOTALL)
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(our_readme)
        run("git add README.md")
        run('git commit -m "Resolve README merge conflict - keep LeafTrack-SG readme"')
        p("  README conflict resolved.")

# ── STEP 10: Push ─────────────────────────────────────────────────
p("\n[Step 10] Pushing to GitHub...")
p("  Remote: https://github.com/sdnaziya/Crop-Disease-prediction")
p()
p("  NOTE: If git asks for credentials:")
p("    Username: sdnaziya")
p("    Password: your Personal Access Token from github.com/settings/tokens")
p()

out, code = run("git push origin main")

# Save log
LOG = os.path.join(ROOT, "fix_and_push.log")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(OUT))

p("\n" + "=" * 55)
if code == 0:
    p("SUCCESS - Project pushed to GitHub")
    p("URL: https://github.com/sdnaziya/Crop-Disease-prediction")
else:
    p(f"Push returned code {code}")
    p("Run this in Command Prompt:")
    p("  git push origin main")
    p("  (Use your Personal Access Token as password)")
p("=" * 55)
p(f"\nLog saved: {LOG}")
