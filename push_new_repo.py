"""Push to new repo. Run: venv\Scripts\python.exe push_new_repo.py"""
import subprocess, os

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
OUT  = []

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    OUT.append(f"$ {cmd}\n{out}")
    print(f"$ {cmd}", flush=True)
    if out: print(out, flush=True)
    return out, r.returncode

print("=" * 55, flush=True)
print("LeafTrack-SG => https://github.com/sdnaziya/Crop-Disease-prediction", flush=True)
print("=" * 55, flush=True)

# 1. Show current remotes
print("\n[1] Current remotes:", flush=True)
run("git remote -v")

# 2. Remove old origin if it exists
print("\n[2] Updating remote to new repo...", flush=True)
run("git remote remove origin")
run("git remote add origin https://github.com/sdnaziya/Crop-Disease-prediction.git")
run("git remote -v")

# 3. Make sure requirements.txt is committed
print("\n[3] Staging requirements.txt and any other changes...", flush=True)
run("git add requirements.txt")
run("git add .gitignore")
run("git add -A")

out, _ = run("git status --short")
if out:
    run('git commit -m "LeafTrack-SG - Crop Disease Prediction System"')
else:
    print("  Nothing new to commit.", flush=True)

# 4. Show what will be pushed
print("\n[4] Commits to push:", flush=True)
run("git log --oneline -5")

# 5. Push
print("\n[5] Pushing to Crop-Disease-prediction...", flush=True)
out, code = run("git push -u origin main --force")

# Save log
with open(os.path.join(ROOT, "push_new_repo.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(OUT))

if code == 0:
    print("  SUCCESS", flush=True)
    print("  https://github.com/sdnaziya/Crop-Disease-prediction", flush=True)
else:
    print(f"\nFAILED Exit code {code}", flush=True)
    print("  Run manually:", flush=True)
    print("  git push -u origin main --force", flush=True)
