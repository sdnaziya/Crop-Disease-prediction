"""
Startup diagnostic — identifies exactly what crashes on import.
Run: venv\Scripts\python.exe startup_check.py
Writes results to startup_check.log
"""
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LOG = os.path.join(os.path.dirname(__file__), "startup_check.log")
lines = []
def p(s=""): lines.append(str(s)); print(s, flush=True)

p("=" * 60)
p("LEAFTRACK-SG STARTUP DIAGNOSTIC")
p("=" * 60)

steps = [
    ("config",                    "import config"),
    ("flask",                     "import flask"),
    ("flask_cors",                "import flask_cors"),
    ("database.db",               "from database.db import init_db, populate_disease_library"),
    ("routes.auth_routes",        "from routes.auth_routes import auth_bp"),
    ("routes.history_routes",     "from routes.history_routes import history_bp"),
    ("routes.progression_routes", "from routes.progression_routes import progression_bp"),
    ("routes.prediction_routes",  "from routes.prediction_routes import prediction_bp"),
    ("init_db()",                 None),   # run init_db after imports
    ("create_app()",              None),   # run create_app after imports
]

imports_ok = True
for label, stmt in steps:
    if stmt is None:
        continue
    try:
        exec(stmt)
        p(f"  OK  {label}")
    except Exception as e:
        p(f"  !! FAIL  {label}")
        p(f"     {type(e).__name__}: {e}")
        p(traceback.format_exc())
        imports_ok = False

# Try running init_db
if imports_ok:
    try:
        from database.db import init_db
        init_db()
        p("  OK  init_db()")
    except Exception as e:
        p(f"  !! FAIL  init_db()")
        p(f"     {type(e).__name__}: {e}")
        p(traceback.format_exc())
        imports_ok = False

# Try create_app
if imports_ok:
    try:
        from app import create_app
        app = create_app()
        p("  OK  create_app()")
    except Exception as e:
        p(f"  !! FAIL  create_app()")
        p(f"     {type(e).__name__}: {e}")
        p(traceback.format_exc())
        imports_ok = False

p()
p("=" * 60)
if imports_ok:
    p("All imports and app creation succeeded.")
    p("The Flask app should start. Run:")
    p("  venv\\Scripts\\python.exe app.py")
else:
    p("One or more imports FAILED — this is why the server won't start.")
    p("Fix the errors above, then run app.py again.")
p("=" * 60)

with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
p(f"\nLog saved to {LOG}")
