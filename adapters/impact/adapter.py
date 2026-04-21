"""
IMPACT Telemetry → OSF Signal Adapter

Purpose:
- Represent business-visible impact (tickets, SLA risk)
- Simulate ServiceNow / ITSM signals
- Strengthen correlation confidence

Design:
- Schema-compliant signal types
- Conservative severity
- No causation logic
"""

import json
import uuid
import pandas as pd
import os
import sys

SERVICE_NAME = "Web-Browsing-Service"
SOURCE_NAME = "ITSM-System"

REQUIRED_COLUMNS = {"timestamp", "ticket_count"}

def classify_severity(ticket_count: int) -> str:
    if ticket_count < 5:
        return "INFO"
    elif ticket_count < 15:
        return "LOW"
    elif ticket_count < 30:
        return "MEDIUM"
    else:
        return "HIGH"


def classify_trend(current: int, previous: int | None) -> str:
    if previous is None:
        return "UNKNOWN"
    if current > previous:
        return "UP"
    if current < previous:
        return "DOWN"
    return "FLAT"


def generate_signals(input_csv: str, output_json: str) -> None:
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input file not found: {input_csv}")

    df = pd.read_csv(
        input_csv,
        sep=None,
        engine="python",
        encoding="utf-8"
    )

    df.columns = [
        c.encode("ascii", errors="ignore").decode().strip().lower()
        for c in df.columns
    ]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")

    signals = []
    previous_count = None

    for _, row in df.iterrows():
        count = int(row["ticket_count"])
        severity = classify_severity(count)
        trend = classify_trend(count, previous_count)

        signals.append({
            "signal_id": str(uuid.uuid4()),
            "timestamp": row["timestamp"].isoformat(),
            "service": SERVICE_NAME,
            "domain": "IMPACT",
            "signal_type": "TICKET_SPIKE",
            "severity": severity,
            "trend": trend,
            "confidence": "HIGH",
            "source": SOURCE_NAME,
            "description": f"{count} user tickets observed"
        })

        previous_count = count

    os.makedirs(os.path.dirname(output_json), exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(signals, f, indent=2)

    print(f"✅ Generated {len(signals)} IMPACT signals → {output_json}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python adapter.py <input_csv> <output_json>")
        sys.exit(1)

    generate_signals(sys.argv[1], sys.argv[2])
