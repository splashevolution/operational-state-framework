"""
Mozilla Telemetry → OSF Signal Adapter

Purpose:
- Convert public Mozilla telemetry data into OSF-compliant signals
- Enforce strict schema discipline
- Fail fast on malformed input
- Produce deterministic, auditable output

Compliance:
- Public data only
- No PII
- No raw data persistence
- Read-only ingestion
"""

import json
import uuid
import pandas as pd
import os
import sys

# -----------------------------
# Configuration (explicit & auditable)
# -----------------------------
SERVICE_NAME = "Web-Browsing-Service"
SOURCE_NAME = "Mozilla-Telemetry"
TIME_BUCKET = "5min"
BASELINE_CRASH_RATE = 0.02  # 2% baseline
REQUIRED_COLUMNS = {"timestamp", "crash_rate"}

# -----------------------------
# Classification helpers
# -----------------------------
def classify_severity(crash_rate: float) -> str:
    delta = (crash_rate - BASELINE_CRASH_RATE) / BASELINE_CRASH_RATE

    if delta < 0.10:
        return "INFO"
    elif delta < 0.20:
        return "LOW"
    elif delta < 0.40:
        return "MEDIUM"
    elif delta < 0.60:
        return "HIGH"
    else:
        return "CRITICAL"


def classify_trend(current: float, previous: float | None) -> str:
    if previous is None:
        return "UNKNOWN"
    if current > previous:
        return "UP"
    if current < previous:
        return "DOWN"
    return "FLAT"


# -----------------------------
# Core adapter logic
# -----------------------------
def generate_signals(input_csv: str, output_json: str) -> None:
    # ---- Input validation ----
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input file not found: {input_csv}")

    # ---- Load CSV safely (handles tabs, BOM, unicode junk) ----
    df = pd.read_csv(
        input_csv,
        encoding="utf-8",
        engine="python",
        sep=None  # auto-detect delimiter (comma/tab)
    )

    # ---- Normalize headers defensively ----
    df.columns = [
        c.encode("ascii", errors="ignore").decode().strip().lower()
        for c in df.columns
    ]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # ---- Normalize and sort timestamps ----
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"])
    df = df.sort_values("timestamp")

    if df.empty:
        raise ValueError("No valid rows after timestamp normalization.")

    # ---- Time-bucket aggregation ----
    grouped = df.resample(TIME_BUCKET, on="timestamp").mean(numeric_only=True)

    if grouped.empty:
        raise ValueError("No data after resampling. Check timestamps and bucket size.")

    # ---- Signal generation ----
    signals: list[dict] = []
    previous_rate: float | None = None

    for ts, row in grouped.iterrows():
        crash_rate = float(row["crash_rate"])

        severity = classify_severity(crash_rate)
        trend = classify_trend(crash_rate, previous_rate)

        signal = {
            "signal_id": str(uuid.uuid4()),
            "timestamp": ts.isoformat(),
            "service": SERVICE_NAME,
            "domain": "EXPERIENCE",
            "signal_type": "CRASH_RATE",
            "severity": severity,
            "trend": trend,
            "confidence": "MEDIUM",
            "source": SOURCE_NAME,
            "description": f"Crash rate {crash_rate:.2%}, trend {trend}"
        }

        signals.append(signal)
        previous_rate = crash_rate

    # ---- Safe output ----
    os.makedirs(os.path.dirname(output_json), exist_ok=True)

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(signals, f, indent=2)

    print(f"✅ Generated {len(signals)} OSF signals → {output_json}")


# -----------------------------
# CLI entry point
# -----------------------------
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python adapter.py <input_csv> <output_json>")
        sys.exit(1)

    generate_signals(sys.argv[1], sys.argv[2])
