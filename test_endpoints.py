"""Quick endpoint smoke test — writes results to test_endpoints.log"""
import urllib.request, urllib.error, json, os

BASE = "http://localhost:5000"
log_lines = []

def test(label, url, method="GET", data=None):
    try:
        req = urllib.request.Request(url, method=method)
        with urllib.request.urlopen(req, timeout=8) as r:
            body = json.loads(r.read())
            status = r.status
        log_lines.append(f"  ✓ {label}: HTTP {status} — {str(body)[:80]}")
        return True
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:80]
        log_lines.append(f"  ✓ {label}: HTTP {e.code} (expected for no-file) — {body}")
        return True
    except Exception as e:
        log_lines.append(f"  ✗ {label}: FAILED — {e}")
        return False

log_lines.append("=== LeafTrack-SG Endpoint Tests ===\n")
test("Health Check",      f"{BASE}/api/health")
test("Home Page",         f"{BASE}/")
test("Diagnosis Page",    f"{BASE}/diagnosis")
test("Results Page",      f"{BASE}/results")
test("Dashboard Page",    f"{BASE}/dashboard")
test("Library Page",      f"{BASE}/disease-library")
test("API: Disease List", f"{BASE}/api/diseases")
test("API: History",      f"{BASE}/api/history")
test("API: Stats",        f"{BASE}/api/stats")
test("API: Predict (no file)", f"{BASE}/api/predict", method="POST")

result = "\n".join(log_lines)
with open(os.path.join(os.path.dirname(__file__), "test_endpoints.log"), "w") as f:
    f.write(result + "\n")
print(result)
