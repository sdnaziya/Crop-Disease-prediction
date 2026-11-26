"""
LeafTrack-SG Database Module
Handles SQLite database initialization and operations.
"""
import sqlite3
import json
import os
from datetime import datetime

# Resolve path relative to this file
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "database", "leaftrack.db")


def get_connection():
    """
    Return a connection to the SQLite database.
    - timeout=30  : wait up to 30 s for a locked DB before raising an error
    - WAL mode    : allows concurrent reads; serialises writes without blocking
    - isolation   : explicit transactions give us control over commit/rollback
    """
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    # WAL journal mode prevents "database is locked" under concurrent access
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=30000")  # 30 s busy-timeout at SQLite level
    return conn


def init_db():
    """Create all required tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            filename        TEXT NOT NULL,
            crop_name       TEXT,
            disease_name    TEXT,
            confidence      REAL,
            is_healthy      INTEGER DEFAULT 0,
            severity        TEXT,
            infection_pct   REAL,
            gradcam_path    TEXT,
            overlay_path    TEXT,
            report_path     TEXT,
            full_result     TEXT,
            session_id      TEXT,
            uncertainty     REAL DEFAULT 0.0,
            created_at      TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS disease_library (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_name       TEXT NOT NULL,
            disease_name    TEXT NOT NULL,
            symptoms        TEXT,
            description     TEXT,
            prevention      TEXT,
            class_label     TEXT UNIQUE
        )
    """)

    # ── Monitoring sessions ───────────────────────────────────────────────────
    # A session groups multiple uploads of the SAME plant over time so the user
    # can track whether the disease is improving, worsening, or stable.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS monitoring_sessions (
            id              TEXT PRIMARY KEY,
            plant_label     TEXT NOT NULL,
            crop_name       TEXT NOT NULL,
            disease_name    TEXT,
            created_at      TEXT DEFAULT (datetime('now','localtime')),
            updated_at      TEXT DEFAULT (datetime('now','localtime')),
            notes           TEXT DEFAULT ''
        )
    """)

    # Backfill: add session_id + uncertainty columns to existing predictions table
    # (safe no-op if they already exist)
    for col, definition in [("session_id", "TEXT"), ("uncertainty", "REAL DEFAULT 0.0")]:
        try:
            cursor.execute(f"ALTER TABLE predictions ADD COLUMN {col} {definition}")
        except Exception:
            pass  # Column already exists

    # ── Users table (for authentication) ─────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            email      TEXT UNIQUE NOT NULL,
            password   TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialized.")


def save_prediction(data: dict) -> int:
    """Insert a prediction record and return its row id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO predictions
            (filename, crop_name, disease_name, confidence, is_healthy,
             severity, infection_pct, gradcam_path, overlay_path,
             report_path, full_result)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("filename", ""),
        data.get("crop_name", ""),
        data.get("disease_name", ""),
        data.get("confidence", 0.0),
        int(data.get("is_healthy", False)),
        data.get("severity", ""),
        data.get("infection_pct", 0.0),
        data.get("gradcam_path", ""),
        data.get("overlay_path", ""),
        data.get("report_path", ""),
        json.dumps(data),
    ))
    row_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return row_id


def get_history(limit: int = 50) -> list:
    """Return the most recent predictions."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, filename, crop_name, disease_name, confidence,
               is_healthy, severity, infection_pct, created_at
        FROM predictions
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_stats() -> dict:
    """Return aggregate statistics for the dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM predictions")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as cnt FROM predictions WHERE is_healthy = 1")
    healthy = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COUNT(*) as cnt FROM predictions WHERE is_healthy = 0")
    diseased = cursor.fetchone()["cnt"]

    cursor.execute("""
        SELECT disease_name, COUNT(*) as cnt
        FROM predictions
        WHERE is_healthy = 0
        GROUP BY disease_name
        ORDER BY cnt DESC
        LIMIT 10
    """)
    disease_dist = [dict(r) for r in cursor.fetchall()]

    cursor.execute("""
        SELECT severity, COUNT(*) as cnt
        FROM predictions
        WHERE is_healthy = 0
        GROUP BY severity
    """)
    severity_dist = [dict(r) for r in cursor.fetchall()]

    conn.close()
    return {
        "total": total,
        "healthy": healthy,
        "diseased": diseased,
        "disease_distribution": disease_dist,
        "severity_distribution": severity_dist,
    }


def get_disease_library() -> list:
    """Return all disease library entries."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM disease_library ORDER BY crop_name, disease_name")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def populate_disease_library():
    """Seed the disease library with PlantVillage disease data."""
    diseases = [
        # Apple
        ("Apple", "Apple Scab", "Dark, rough lesions on leaves and fruit; premature defoliation.",
         "Caused by the fungus Venturia inaequalis. Thrives in cool, wet spring weather.",
         "Apply fungicides at bud break; remove fallen leaves; plant resistant cultivars.",
         "Apple___Apple_scab"),
        ("Apple", "Black Rot", "Circular leaf spots with purple margins; mummified fruits.",
         "Caused by Botryosphaeria obtusa. Enters through wounds and lenticels.",
         "Prune infected branches; remove mummified fruit; apply copper fungicides.",
         "Apple___Black_rot"),
        ("Apple", "Cedar Apple Rust", "Bright orange-yellow leaf spots; spore tubes on fruit.",
         "Requires both apple and cedar/juniper trees to complete lifecycle.",
         "Remove nearby juniper hosts; apply fungicides; use resistant varieties.",
         "Apple___Cedar_apple_rust"),
        ("Apple", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Maintain good orchard hygiene.", "Apple___healthy"),

        # Blueberry
        ("Blueberry", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Regular monitoring.", "Blueberry___healthy"),

        # Cherry
        ("Cherry", "Powdery Mildew", "White powdery coating on leaves; stunted shoot growth.",
         "Caused by Podosphaera clandestina. Favors warm days and cool nights.",
         "Apply sulfur or potassium bicarbonate; improve air circulation.",
         "Cherry_(including_sour)___Powdery_mildew"),
        ("Cherry", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Maintain airflow.", "Cherry_(including_sour)___healthy"),

        # Corn / Maize
        ("Corn", "Cercospora Leaf Spot / Gray Leaf Spot", "Rectangular gray lesions between leaf veins.",
         "Caused by Cercospora zeae-maydis. Severe in warm, humid conditions.",
         "Rotate crops; plant resistant hybrids; apply fungicides.",
         "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot"),
        ("Corn", "Common Rust", "Circular to elongated, brick-red pustules on both leaf surfaces.",
         "Caused by Puccinia sorghi. Spreads rapidly in cool, moist weather.",
         "Plant rust-resistant hybrids; apply fungicides if severe.",
         "Corn_(maize)___Common_rust_"),
        ("Corn", "Northern Leaf Blight", "Long, elliptical, gray-green lesions on leaves.",
         "Caused by Setosphaeria turcica. Favors moderate temperatures and high humidity.",
         "Plant resistant varieties; rotate crops; apply fungicides.",
         "Corn_(maize)___Northern_Leaf_Blight"),
        ("Corn", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Monitor regularly.", "Corn_(maize)___healthy"),

        # Grape
        ("Grape", "Black Rot", "Circular leaf lesions with black margins; shriveled mummified berries.",
         "Caused by Guignardia bidwellii. Spreads rapidly in warm, humid conditions.",
         "Remove mummified fruit; apply fungicides from bud break; ensure airflow.",
         "Grape___Black_rot"),
        ("Grape", "Esca (Black Measles)", "Tiger-stripe leaf pattern; dark spots on berries.",
         "Caused by several fungal species including Phaeomoniella chlamydospora.",
         "Avoid large pruning wounds; apply wound sealants; remove infected wood.",
         "Grape___Esca_(Black_Measles)"),
        ("Grape", "Leaf Blight (Isariopsis Leaf Spot)", "Angular, dark brown lesions with yellow halos.",
         "Caused by Pseudocercospora vitis. Favors humid conditions.",
         "Apply copper fungicides; remove infected debris; improve canopy aeration.",
         "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)"),
        ("Grape", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Regular canopy management.", "Grape___healthy"),

        # Orange
        ("Orange", "Haunglongbing (Citrus Greening)", "Blotchy, asymmetric yellow mottling on leaves.",
         "Caused by Candidatus Liberibacter asiaticus; spread by Asian citrus psyllid.",
         "Control psyllid populations; remove infected trees; use certified planting material.",
         "Orange___Haunglongbing_(Citrus_greening)"),

        # Peach
        ("Peach", "Bacterial Spot", "Small, water-soaked leaf spots turning brown; shot-hole appearance.",
         "Caused by Xanthomonas arboricola. Severe in wet spring conditions.",
         "Apply copper sprays; plant resistant varieties; avoid overhead irrigation.",
         "Peach___Bacterial_spot"),
        ("Peach", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Prune for good airflow.", "Peach___healthy"),

        # Bell Pepper
        ("Pepper Bell", "Bacterial Spot", "Small, water-soaked spots with yellow halos on leaves.",
         "Caused by Xanthomonas campestris. Favors warm, wet weather.",
         "Use disease-free seed; apply copper bactericides; avoid overhead watering.",
         "Pepper,_bell___Bacterial_spot"),
        ("Pepper Bell", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Good cultural practices.", "Pepper,_bell___healthy"),

        # Potato
        ("Potato", "Early Blight", "Circular dark brown lesions with concentric rings (target-like).",
         "Caused by Alternaria solani. Worse on stressed plants; favors warm, humid conditions.",
         "Rotate crops; apply fungicides; ensure adequate nutrition.",
         "Potato___Early_blight"),
        ("Potato", "Late Blight", "Water-soaked dark lesions; white sporulation on leaf undersides.",
         "Caused by Phytophthora infestans. The pathogen responsible for the Irish Potato Famine.",
         "Apply preventative fungicides; remove infected debris; plant resistant varieties.",
         "Potato___Late_blight"),
        ("Potato", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Monitor for early symptoms.", "Potato___healthy"),

        # Raspberry
        ("Raspberry", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Prune canes regularly.", "Raspberry___healthy"),

        # Soybean
        ("Soybean", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Maintain field hygiene.", "Soybean___healthy"),

        # Squash
        ("Squash", "Powdery Mildew", "White powdery patches on upper leaf surfaces.",
         "Caused by Podosphaera xanthii. Thrives in warm, dry conditions.",
         "Apply potassium bicarbonate or sulfur; improve airflow; remove infected leaves.",
         "Squash___Powdery_mildew"),

        # Strawberry
        ("Strawberry", "Leaf Scorch", "Small, dark purple spots; leaves turn reddish-purple.",
         "Caused by Diplocarpon earlianum. Favors wet conditions.",
         "Remove infected leaves; apply fungicides; use resistant varieties.",
         "Strawberry___Leaf_scorch"),
        ("Strawberry", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Good air circulation.", "Strawberry___healthy"),

        # Tomato
        ("Tomato", "Bacterial Spot", "Small, water-soaked spots with yellow halos.",
         "Caused by Xanthomonas vesicatoria. Spreads in warm, wet conditions.",
         "Use copper sprays; plant resistant varieties; avoid overhead irrigation.",
         "Tomato___Bacterial_spot"),
        ("Tomato", "Early Blight", "Concentric ring lesions (target spots) on lower leaves.",
         "Caused by Alternaria solani. Common in warm, humid conditions.",
         "Rotate crops; apply fungicides; ensure good plant nutrition.",
         "Tomato___Early_blight"),
        ("Tomato", "Late Blight", "Irregular dark, water-soaked lesions; white mold on underside.",
         "Caused by Phytophthora infestans. Rapidly destructive under cool, moist conditions.",
         "Apply fungicides preventatively; remove infected plants; use resistant varieties.",
         "Tomato___Late_blight"),
        ("Tomato", "Leaf Mold", "Pale green to yellow spots on upper surface; olive-green mold below.",
         "Caused by Passalora fulva. Favors high humidity.",
         "Improve greenhouse ventilation; apply fungicides; remove infected leaves.",
         "Tomato___Leaf_Mold"),
        ("Tomato", "Septoria Leaf Spot", "Small circular spots with dark borders and white centers.",
         "Caused by Septoria lycopersici. Begins on lower leaves.",
         "Apply copper fungicides; remove infected leaves; avoid wetting foliage.",
         "Tomato___Septoria_leaf_spot"),
        ("Tomato", "Spider Mites (Two-Spotted Spider Mite)", "Fine stippling on leaves; webbing on undersides.",
         "Caused by Tetranychus urticae. Thrives in hot, dry conditions.",
         "Apply miticides; use predatory mites; maintain plant moisture.",
         "Tomato___Spider_mites Two-spotted_spider_mite"),
        ("Tomato", "Target Spot", "Circular lesions with concentric rings and yellow halos.",
         "Caused by Corynespora cassiicola. Favors warm, wet conditions.",
         "Apply fungicides; improve air circulation; rotate crops.",
         "Tomato___Target_Spot"),
        ("Tomato", "Tomato Yellow Leaf Curl Virus", "Upward curling, yellowing leaves; stunted plants.",
         "Caused by TYLCV; transmitted by whiteflies.",
         "Control whitefly populations; use resistant varieties; remove infected plants.",
         "Tomato___Tomato_Yellow_Leaf_Curl_Virus"),
        ("Tomato", "Tomato Mosaic Virus", "Mosaic leaf patterns; distorted, fern-like leaves.",
         "Caused by ToMV; spreads through infected tools and hands.",
         "Sanitize tools; wash hands; use resistant cultivars.",
         "Tomato___Tomato_mosaic_virus"),
        ("Tomato", "Healthy", "No visible disease symptoms.", "Leaf is healthy.", "Maintain good growing conditions.", "Tomato___healthy"),
    ]

    conn = get_connection()
    cursor = conn.cursor()
    for (crop, disease, symptoms, desc, prevention, label) in diseases:
        cursor.execute("""
            INSERT OR IGNORE INTO disease_library
                (crop_name, disease_name, symptoms, description, prevention, class_label)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (crop, disease, symptoms, desc, prevention, label))
    conn.commit()
    conn.close()
    print(f"[DB] Disease library populated with {len(diseases)} entries.")


# ─── Monitoring Session Functions ─────────────────────────────────────────────

def create_monitoring_session(session_id: str, plant_label: str,
                               crop_name: str, disease_name: str = "",
                               notes: str = "") -> None:
    """Create a new monitoring session for a plant."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT OR IGNORE INTO monitoring_sessions
            (id, plant_label, crop_name, disease_name, created_at, updated_at, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (session_id, plant_label, crop_name, disease_name, now, now, notes))
    conn.commit()
    conn.close()


def link_prediction_to_session(pred_id: int, session_id: str) -> None:
    """Associate a prediction with a monitoring session."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE predictions SET session_id = ? WHERE id = ?",
        (session_id, pred_id)
    )
    # Update session updated_at
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "UPDATE monitoring_sessions SET updated_at = ? WHERE id = ?",
        (now, session_id)
    )
    conn.commit()
    conn.close()


def get_all_sessions() -> list:
    """Return all monitoring sessions with their latest infection percentage."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            s.id, s.plant_label, s.crop_name, s.disease_name,
            s.created_at, s.updated_at, s.notes,
            COUNT(p.id)       AS total_scans,
            MAX(p.infection_pct) AS latest_infection_pct,
            MIN(p.infection_pct) AS min_infection_pct
        FROM monitoring_sessions s
        LEFT JOIN predictions p ON p.session_id = s.id
        GROUP BY s.id
        ORDER BY s.updated_at DESC
    """)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_session_predictions(session_id: str) -> list:
    """Return all predictions belonging to a monitoring session, oldest first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, crop_name, disease_name, confidence,
               is_healthy, severity, infection_pct,
               uncertainty, created_at, full_result
        FROM predictions
        WHERE session_id = ?
        ORDER BY created_at ASC
    """, (session_id,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_session_by_id(session_id: str) -> dict:
    """Return a single monitoring session record."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM monitoring_sessions WHERE id = ?", (session_id,)
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else {}


def save_uncertainty(pred_id: int, uncertainty: float) -> None:
    """Update the uncertainty score for a prediction."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE predictions SET uncertainty = ? WHERE id = ?",
        (round(uncertainty, 4), pred_id)
    )
    conn.commit()
    conn.close()


# Initialize and seed on first import
if not os.path.exists(DB_PATH):
    init_db()
    populate_disease_library()
else:
    # Ensure schema exists even if DB file already exists
    init_db()


# ─── User / Auth Functions ─────────────────────────────────────────────────────

def create_user(name: str, email: str, hashed_password: str) -> dict:
    """
    Insert a new user and return their record.
    Raises sqlite3.IntegrityError if the email already exists.
    """
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password),
        )
        conn.commit()
        row = conn.execute(
            "SELECT id, name, email FROM users WHERE email = ?", (email,)
        ).fetchone()
        return dict(row)
    finally:
        conn.close()


def get_user_by_email(email: str) -> dict:
    """Return the full user row for a given email, or {} if not found."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, name, email, password FROM users WHERE email = ?",
            (email,),
        ).fetchone()
        return dict(row) if row else {}
    finally:
        conn.close()
