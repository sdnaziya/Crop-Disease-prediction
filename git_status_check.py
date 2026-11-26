"""Check git state fully. Run: venv\Scripts\python.exe git_status_check.py"""
import subprocess, os
ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
OUT = []

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    OUT.append(f"CMD: {cmd}\n{out}\n")
    return out, r.returncode

print("=== GIT STATE ===", flush=True)
for cmd in [
    "git status",
    "git remote -v",
    "git log --oneline -8",
    "git branch -a",
    "git stash list",
    "git rebase --show-current-operation 2>&1 || echo no_rebase",
]:
    out, _ = run(cmd)
    print(f"\n--- {cmd} ---")
    print(out)

print("\n=== LARGE FILES IN INDEX ===")
out, _ = run("git ls-files")
large = []
for f in out.splitlines():
    fp = os.path.join(ROOT, f)
    if os.path.exists(fp):
        mb = os.path.getsize(fp) / 1024 / 1024
        if mb > 90:
            large.append((mb, f))
            print(f"  LARGE {mb:.0f} MB  {f}")
if not large:
    print("  None over 90 MB")

LOG = os.path.join(ROOT, "git_state.log")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(OUT))
print(f"\nLog saved: {LOG}")
