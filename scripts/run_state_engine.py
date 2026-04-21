"""
OSF State Engine Runner

Purpose:
- Load OSF signals from disk
- Execute the OSF state engine
- Print human-readable results

This script contains NO business logic.
It exists only to wire components together.
"""

import json
from datetime import datetime, timezone
from core.state_engine import determine_service_state

SIGNALS_FILE = "output/osf-signals.json"


def main():
    # ---- Load signals ----
    with open(SIGNALS_FILE, "r", encoding="utf-8") as f:
        signals = json.load(f)

    # ---- Evaluate state (UTC, timezone-aware) ----
    result = determine_service_state(
        signals=signals,
        as_of=datetime.now(timezone.utc)
    )

    print("\n=== OSF STATE RESULT ===")
    print(f"Service      : {result['service']}")
    print(f"State        : {result['state']}")
    print(f"Evaluated At : {result['evaluated_at']}")

    print("\n--- Reasons ---")
    for r in result["reason"]:
        print(f"- {r}")

    print("\n--- Evidence ---")
    for e in result["evidence"]:
        print(
            f"[{e['domain']}] {e['signal_type']} | "
            f"Severity={e['severity']} | Trend={e['trend']}"
        )


if __name__ == "__main__":
    main()
