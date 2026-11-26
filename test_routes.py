"""Test all routes are reachable. Run while app.py is running."""
import urllib.request, json, sys

BASE = "http://127.0.0.1:5000"
PASS, FAIL = [], []

def check(label, url, expected_status=200):
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as r:
            status = r.status
        if status == expected_status:
            PASS.append(f"  PASS  {status}  {label}")
        else:
            FAIL.append(f"  FAIL  {status} (expected {expected_status})  {label}")
    except urllib.error.HTTPError as e:
        # 302 redirect to login is expected for protected routes
        if e.code == 302:
            PASS.append(f"  PASS  302→/login  {label}")
        else:
            FAIL.append(f"  FAIL  HTTP {e.code}  {label}")
    except Exception as e:
        FAIL.append(f"  FAIL  {type(e).__name__}: {e}  {label}")

check("Home page",          f"{BASE}/")
check("Login page",         f"{BASE}/login")
check("Signup page",        f"{BASE}/signup")
check("Diagnosis page",     f"{BASE}/diagnosis")
check("Results page",       f"{BASE}/results")
check("Disease library",    f"{BASE}/disease-library")
check("Dashboard (→login)", f"{BASE}/dashboard")
check("Report (→login)",    f"{BASE}/report")
check("API health",         f"{BASE}/api/health")
check("API diseases",       f"{BASE}/api/diseases")

print("\n=== Route Test Results ===")
for m in PASS: print(m)
for m in FAIL: print(m)
print(f"\nPassed: {len(PASS)}  Failed: {len(FAIL)}")

with open("test_routes.log", "w") as f:
    f.write("\n".join(PASS + FAIL))
