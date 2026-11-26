"""
LeafTrack-SG – Disease Progression Analysis Service
=====================================================
Compares sequential leaf diagnoses within a monitoring session and
derives trend direction, rate of change, early-warning alerts, and
recovery status from actual stored AI results.

This module makes NO future predictions. Every output is computed
directly from stored diagnosis records (actual model outputs).
"""
import json
from datetime import datetime


# ── Trend classification thresholds ──────────────────────────────────────────
# Change in infection % between consecutive scans that qualifies as a trend
TREND_WORSENING_THRESHOLD  =  3.0   # +3 pp  → Worsening
TREND_IMPROVING_THRESHOLD  = -3.0   # −3 pp  → Improving
# (between −3 and +3 → Stable)

ALERT_RAPID_INCREASE       = 10.0   # single-scan jump > 10 pp triggers alert
ALERT_HIGH_SEVERITY_LEVEL  = 50.0   # absolute > 50% triggers high-severity alert


def analyse_progression(session_predictions: list) -> dict:
    """
    Analyse a list of prediction records (oldest→newest) for one session.

    Args:
        session_predictions: list of dicts from db.get_session_predictions()
                             Each dict must have: infection_pct, severity,
                             disease_name, created_at, id, uncertainty

    Returns:
        dict with:
            data_points         – list of {date, infection_pct, severity, scan_id}
            trend               – 'Improving' | 'Worsening' | 'Stable' | 'Insufficient Data'
            trend_color         – hex color for the trend badge
            avg_change_per_scan – mean change in infection_pct per scan (signed float)
            overall_change      – total change from first to last scan (signed float)
            alerts              – list of alert dicts {level, message, scan_id}
            summary             – human-readable paragraph
            recovery_detected   – bool
            scan_count          – int
    """
    if not session_predictions:
        return _empty_result("No scan records found for this session.")

    # ── Build clean data points ───────────────────────────────────────────────
    data_points = []
    for p in session_predictions:
        pct = p.get("infection_pct") or 0.0
        data_points.append({
            "scan_id":       p.get("id"),
            "date":          p.get("created_at", ""),
            "infection_pct": round(float(pct), 2),
            "severity":      p.get("severity", "—"),
            "disease_name":  p.get("disease_name", "—"),
            "is_healthy":    bool(p.get("is_healthy", False)),
            "uncertainty":   round(float(p.get("uncertainty") or 0.0) * 100, 1),
        })

    scan_count = len(data_points)

    if scan_count < 2:
        return {
            **_empty_result("Only one scan recorded. Upload a follow-up image to track progression."),
            "data_points": data_points,
            "scan_count":  scan_count,
        }

    # ── Compute per-scan deltas ───────────────────────────────────────────────
    deltas = []
    for i in range(1, len(data_points)):
        prev = data_points[i - 1]["infection_pct"]
        curr = data_points[i]["infection_pct"]
        deltas.append(round(curr - prev, 2))

    overall_change      = round(data_points[-1]["infection_pct"] - data_points[0]["infection_pct"], 2)
    avg_change_per_scan = round(sum(deltas) / len(deltas), 2) if deltas else 0.0

    # ── Classify overall trend ────────────────────────────────────────────────
    if avg_change_per_scan > TREND_WORSENING_THRESHOLD:
        trend       = "Worsening"
        trend_color = "#C62828"
        trend_icon  = "fa-arrow-trend-up"
    elif avg_change_per_scan < TREND_IMPROVING_THRESHOLD:
        trend       = "Improving"
        trend_color = "#2E7D32"
        trend_icon  = "fa-arrow-trend-down"
    else:
        trend       = "Stable"
        trend_color = "#F57F17"
        trend_icon  = "fa-minus"

    # Recovery: last scan healthy or infection < 5% after previously being diseased
    latest = data_points[-1]
    first  = data_points[0]
    recovery_detected = (
        latest["is_healthy"] and not first["is_healthy"]
    ) or (
        latest["infection_pct"] < 5.0 and first["infection_pct"] > 10.0
    )
    if recovery_detected:
        trend = "Recovering"
        trend_color = "#1565C0"
        trend_icon  = "fa-heart-circle-check"

    # ── Generate alerts ───────────────────────────────────────────────────────
    alerts = []
    for i, delta in enumerate(deltas):
        if delta >= ALERT_RAPID_INCREASE:
            alerts.append({
                "level":   "critical",
                "scan_id": data_points[i + 1]["scan_id"],
                "date":    data_points[i + 1]["date"],
                "message": (
                    f"Rapid increase of {delta:+.1f}% in infected area detected "
                    f"between scan {i + 1} and scan {i + 2}. "
                    "Immediate treatment is strongly recommended."
                ),
            })

    # High absolute severity alert
    if latest["infection_pct"] >= ALERT_HIGH_SEVERITY_LEVEL:
        alerts.append({
            "level":   "warning",
            "scan_id": latest["scan_id"],
            "date":    latest["date"],
            "message": (
                f"Current infection level is {latest['infection_pct']:.1f}% — classified as High severity. "
                "Consult an agronomist urgently."
            ),
        })

    # Improvement alert (positive feedback)
    if overall_change <= -15.0:
        alerts.append({
            "level":   "success",
            "scan_id": latest["scan_id"],
            "date":    latest["date"],
            "message": (
                f"Significant improvement detected. Total infection reduction: {abs(overall_change):.1f}%. "
                "Current treatment appears to be working."
            ),
        })

    # Uncertainty alert
    uncertain_scans = [d for d in data_points if d.get("uncertainty", 0) > 60.0]
    if uncertain_scans:
        alerts.append({
            "level":   "info",
            "scan_id": uncertain_scans[-1]["scan_id"],
            "date":    uncertain_scans[-1]["date"],
            "message": (
                f"{len(uncertain_scans)} scan(s) showed high model uncertainty (>60%). "
                "Results for these scans should be verified manually."
            ),
        })

    # ── Build human-readable summary ──────────────────────────────────────────
    duration_str = _duration_str(data_points[0]["date"], data_points[-1]["date"])
    summary = (
        f"Over {scan_count} scans recorded across {duration_str}, "
        f"the infected leaf area changed from {first['infection_pct']:.1f}% "
        f"to {latest['infection_pct']:.1f}% "
        f"(overall change: {overall_change:+.1f}%). "
        f"The average change per scan was {avg_change_per_scan:+.1f} percentage points. "
    )
    if trend == "Recovering":
        summary += "The plant appears to be recovering from the disease."
    elif trend == "Improving":
        summary += "Disease progression is trending downward — current treatment is showing results."
    elif trend == "Worsening":
        summary += "Disease is spreading. Escalate treatment or consult a specialist."
    else:
        summary += "Disease progression appears to be stable — continue monitoring."

    return {
        "data_points":          data_points,
        "trend":                trend,
        "trend_color":          trend_color,
        "trend_icon":           trend_icon,
        "avg_change_per_scan":  avg_change_per_scan,
        "overall_change":       overall_change,
        "alerts":               alerts,
        "summary":              summary,
        "recovery_detected":    recovery_detected,
        "scan_count":           scan_count,
        "first_scan_date":      data_points[0]["date"],
        "latest_scan_date":     data_points[-1]["date"],
        "first_infection_pct":  first["infection_pct"],
        "latest_infection_pct": latest["infection_pct"],
    }


def _empty_result(msg: str) -> dict:
    return {
        "data_points":          [],
        "trend":                "Insufficient Data",
        "trend_color":          "#9E9E9E",
        "trend_icon":           "fa-circle-question",
        "avg_change_per_scan":  0.0,
        "overall_change":       0.0,
        "alerts":               [],
        "summary":              msg,
        "recovery_detected":    False,
        "scan_count":           0,
        "first_scan_date":      "",
        "latest_scan_date":     "",
        "first_infection_pct":  0.0,
        "latest_infection_pct": 0.0,
    }


def _duration_str(start: str, end: str) -> str:
    """Return a human-readable duration between two datetime strings."""
    try:
        fmt = "%Y-%m-%d %H:%M:%S"
        t1 = datetime.strptime(start[:19], fmt)
        t2 = datetime.strptime(end[:19], fmt)
        delta = t2 - t1
        days = delta.days
        if days == 0:
            hours = delta.seconds // 3600
            return f"{hours} hour(s)" if hours > 0 else "less than an hour"
        elif days == 1:
            return "1 day"
        else:
            return f"{days} days"
    except Exception:
        return "an unknown period"
