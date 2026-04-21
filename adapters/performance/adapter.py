"""
Performance Telemetry → OSF Signal Adapter

Purpose:
- Convert APM-style latency data into OSF-compliant signals
- Simulate Datadog / AppDynamics / Elastic APM
- Support multi-domain correlation with EXPERIENCE

Compliance:
- No PII
- Synthetic / open data only
- Read-only ingestion
"""

import json
import uuid
import pandas as pd
import os
import sys

# -----------------------------
# Configuration
# -----------------------------
SERVICE_NAME = "Web-Browsing-Service"
SOURCE_NAME = "Performance-Monitor"
TIME_BUCKET = "5min"

LATENCY_BASELINE_MS = 300
REQUIRED_COLUMNS = {"timestamp", "latency_ms"}

# -----------------------------
# Classification helpers
# -----------------------------
def classify_severity(latency_ms: float) -> str:
    if latency_ms < 1.2 * LATENCY_BASELINE_MS:
        return "INFO"
    elif latency_ms < 1.5 * LATENCY_BASELINE_MS:
        return "LOW"
    elif latency_ms < 2.0 * LATENCY_BASELINE_MS:
        return "MEDIUM"
    elif latency_ms < 3.0 * LATENCY_BASELINE_MS:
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
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input file not found: {input_csv}")

    # Load CSV safely (comma/tab/UTF-8)
    df = pd.read_csv(
        input_csv,
        sep=None,
        engine="python",
        encoding="utf-8"
    )

    # Normalize headers
    df.columns = [
        c.encode("ascii", errors="ignore").decode().strip().lower()
        for c in df.columns
    ]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Normalize timestamps
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")

    if df.empty:
        raise ValueError("No valid rows after timestamp normalization")

    # Aggregate into time buckets
    grouped = df.resample(TIME_BUCKET, on="timestamp").mean(numeric_only=True)

    signals = []
    previous_latency = None

    for ts, row in grouped.iterrows():
        latency = float(row["latency_ms"])
        severity = classify_severity(latency)
        trend = classify_trend(latency, previous_latency)

        signal = {
            "signal_id": str(uuid.uuid4()),
            "timestamp": ts.isoformat(),
            "service": SERVICE_NAME,
            "domain": "PERFORMANCE",
            "signal_type": "LATENCY",
            "severity": severity,
            "trend": trend,
            "confidence": "MEDIUM",
            "source": SOURCE_NAME,
            "description": f"Latency {latency:.0f} ms, trend {trend}"
        }

        signals.append(signal)
        previous_latency = latency

    os.makedirs(os.path.dirname(output_json), exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(signals, f, indent=2)

    print(f"✅ Generated {len(signals)} PERFORMANCE signals → {output_json}")

# -----------------------------
# CLI entry point
# -----------------------------
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python adapter.py <input_csv> <output_json>")
        sys.exit(1)

    generate_signals(sys.argv[1], sys.argv[2])
