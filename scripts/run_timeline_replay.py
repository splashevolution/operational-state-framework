"""
OSF Timeline Replay

Purpose:
- Replay historical OSF signals over time
- Show state transitions (STABLE → DEGRADED → AT-RISK)
- Prove temporal correlation logic

No business logic lives here.
"""

import json
from datetime import datetime, timezone, timedelta
from core.state_engine import determine_service_state

SIGNALS_FILE = "output/osf-signals.json"
STEP_MINUTES = 5  # replay granularity


def load_signals():
    with open(SIGNALS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_time_bounds(signals):
    times = [
        datetime.fromisoformat(s["timestamp"].replace("Z", "+00:00"))
        for s in signals
    ]
    return min(times), max(times)


def main():
    signals = load_signals()

    start_time, end_time = extract_time_bounds(signals)
    current_time = start_time

    last_state = None

    print("\n=== OSF TIMELINE REPLAY ===\n")

    while current_time <= end_time + timedelta(minutes=STEP_MINUTES):
        result = determine_service_state(
            signals=signals,
            as_of=current_time.astimezone(timezone.utc)
        )

        state = result["state"]

        # Print only when state changes (signal-to-noise discipline)
        if state != last_state:
            print(f"[{current_time.isoformat()}] STATE → {state}")

            for reason in result["reason"]:
                print(f"  - {reason}")

            last_state = state
            print()

        current_time += timedelta(minutes=STEP_MINUTES)


if __name__ == "__main__":
    main()
