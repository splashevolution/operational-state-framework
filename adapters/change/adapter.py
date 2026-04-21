"""
CHANGE Telemetry → OSF Signal Adapter

Purpose:
- Represent intentional changes (patch, config, deploy)
- Simulate SCCM / Intune / CI-CD change events
- Provide causal context for correlation

Guarantees:
- Schema-compliant signal_type
- Allowed trend values only
- Defensive CSV parsing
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
SOURCE_NAME = "Change-System"

REQUIRED_COLUMNS = {"timestamp", "change_type", "description"}

# Canonical OSF CHANGE mappings
CHANGE_TYPE_MAP = {
    "PATCH": "PATCH_APPLIED",
    "CONFIG": "CONFIG_CHANGE",
    "DEPLOYMENT": "DEPLOYMENT",
    "VERSION": "VERSION_CHANGE"
}

# -----------------------------
# Core adapter logic
# -----------------------------
def generate_signals(input_csv: str, output_json: str) -> None:
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input file not found: {input_csv}")

    # Defensive CSV parsing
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

    signals = []

    for _, row in df.iterrows():
        raw_type = str(row["change_type"]).upper()

        if raw_type not in CHANGE_TYPE_MAP:
            raise ValueError(
                f"Unsupported change_type '{raw_type}'. "
                f"Allowed: {list(CHANGE_TYPE_MAP.keys())}"
            )

        signals.append({
            "signal_id": str(uuid.uuid4()),
            "timestamp": row["timestamp"].isoformat(),
            "service": SERVICE_NAME,
            "domain": "CHANGE",
            "signal_type": CHANGE_TYPE_MAP[raw_type],
            "severity": "INFO",
            "trend": "UNKNOWN",
            "confidence": "HIGH",
            "source": SOURCE_NAME,
            "description": str(row["description"])
        })

    os.makedirs(os.path.dirname(output_json), exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(signals, f, indent=2)

    print(f"✅ Generated {len(signals)} CHANGE signals → {output_json}")

# -----------------------------
# CLI entry point
# -----------------------------
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python adapter.py <input_csv> <output_json>")
        sys.exit(1)

    generate_signals(sys.argv[1], sys.argv[2])
