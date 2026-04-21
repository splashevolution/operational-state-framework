"""
OSF Demo Runner
----------------
Loads signal files from output/ and runs the state engine.
Includes built-in scenarios for testing all three states.

Usage:
    python demo.py                        # Run against output/ files
    python demo.py --scenario stable      # Built-in STABLE scenario
    python demo.py --scenario degraded    # Built-in DEGRADED scenario
    python demo.py --scenario at-risk     # Built-in AT-RISK scenario
"""

import json
import os
import sys
import glob
from datetime import datetime, timezone
from pathlib import Path

# ── Path setup ────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
sys.path.insert(0, str(BASE_DIR))

from core.state_engine import determine_service_state

# ── Enable ANSI colours on Windows ────────────────────────────────────────────
try:
    import ctypes
    ctypes.windll.kernel32.SetConsoleMode(
        ctypes.windll.kernel32.GetStdHandle(-11), 7
    )
except Exception:
    pass

# ── Terminal colours ───────────────────────────────────────────────────────────
BOLD   = "\033[1m"
RED    = "\033[91m"
YELLOW = "\033[93m"
GREEN  = "\033[92m"
CYAN   = "\033[96m"
DIM    = "\033[2m"
RESET  = "\033[0m"

STATE_COLOURS = {
    "AT-RISK":  RED,
    "DEGRADED": YELLOW,
    "STABLE":   GREEN,
}

DIVIDER = "─" * 55

# ── Built-in scenarios ─────────────────────────────────────────────────────────
# NOTE: severity and domain must be UPPERCASE to match state_engine.py constants
# NOTE: each signal needs: signal_id, signal_type, severity, domain, service,
#       timestamp, description, source, trend, metadata

def _now():
    return datetime.now(timezone.utc).isoformat()

SCENARIOS = {
    "at-risk": [
        {
            "signal_id":   "ar-001",
            "signal_type": "failure",
            "severity":    "CRITICAL",
            "domain":      "FAILURE",
            "service":     "Payment-Service",
            "timestamp":   _now(),
            "description": "Database connection pool exhausted — all threads blocked",
            "source":      "db-monitor",
            "trend":       "WORSENING",
            "metadata":    {}
        },
        {
            "signal_id":   "ar-002",
            "signal_type": "performance",
            "severity":    "HIGH",
            "domain":      "PERFORMANCE",
            "service":     "Payment-Service",
            "timestamp":   _now(),
            "description": "P99 latency spike: 4200ms vs 200ms baseline",
            "source":      "apm-tool",
            "trend":       "WORSENING",
            "metadata":    {}
        },
        {
            "signal_id":   "ar-003",
            "signal_type": "experience",
            "severity":    "HIGH",
            "domain":      "EXPERIENCE",
            "service":     "Payment-Service",
            "timestamp":   _now(),
            "description": "Error rate elevated: 8.3% over last 5 minutes",
            "source":      "error-tracker",
            "trend":       "SUSTAINED",
            "metadata":    {}
        },
        {
            "signal_id":   "ar-004",
            "signal_type": "impact",
            "severity":    "HIGH",
            "domain":      "IMPACT",
            "service":     "Payment-Service",
            "timestamp":   _now(),
            "description": "Checkout failure rate: 12% — revenue impact confirmed",
            "source":      "business-monitor",
            "trend":       "WORSENING",
            "metadata":    {}
        },
    ],

    "degraded": [
        {
            "signal_id":   "dg-001",
            "signal_type": "performance",
            "severity":    "MEDIUM",
            "domain":      "PERFORMANCE",
            "service":     "Search-Service",
            "timestamp":   _now(),
            "description": "P95 latency elevated: 850ms vs 300ms SLO",
            "source":      "apm-tool",
            "trend":       "SUSTAINED",
            "metadata":    {}
        },
        {
            "signal_id":   "dg-002",
            "signal_type": "change",
            "severity":    "MEDIUM",
            "domain":      "CHANGE",
            "service":     "Search-Service",
            "timestamp":   _now(),
            "description": "Config change deployed: search ranking weights updated",
            "source":      "deploy-pipeline",
            "trend":       "EMERGING",
            "metadata":    {}
        },
        {
            "signal_id":   "dg-003",
            "signal_type": "experience",
            "severity":    "MEDIUM",
            "domain":      "EXPERIENCE",
            "service":     "Search-Service",
            "timestamp":   _now(),
            "description": "User-reported search quality drop — 23 support tickets in 30 min",
            "source":      "support-tracker",
            "trend":       "WORSENING",
            "metadata":    {}
        },
    ],

    "stable": [
        {
            "signal_id":   "st-001",
            "signal_type": "performance",
            "severity":    "LOW",
            "domain":      "PERFORMANCE",
            "service":     "Auth-Service",
            "timestamp":   _now(),
            "description": "All endpoints within SLO. P99 latency: 45ms.",
            "source":      "apm-tool",
            "trend":       "STABLE",
            "metadata":    {}
        },
        {
            "signal_id":   "st-002",
            "signal_type": "health",
            "severity":    "LOW",
            "domain":      "HEALTH",
            "service":     "Auth-Service",
            "timestamp":   _now(),
            "description": "Health checks passing — all 6 replicas healthy",
            "source":      "k8s-monitor",
            "trend":       "STABLE",
            "metadata":    {}
        },
    ],
}

# ── Signal loader ──────────────────────────────────────────────────────────────
def load_all_signals(output_dir: Path):
    """Load and merge all JSON signal files from the output directory."""
    signals      = []
    files_loaded = []

    json_files = sorted(glob.glob(str(output_dir / "*.json")))
    if not json_files:
        return [], []

    for filepath in json_files:
        filename = os.path.basename(filepath)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                signals.extend(data)
                files_loaded.append(filename)
            elif isinstance(data, dict) and "signals" in data:
                signals.extend(data["signals"])
                files_loaded.append(filename)
        except (json.JSONDecodeError, IOError) as e:
            print(f"  {YELLOW}Warning: Could not load {filename}: {e}{RESET}")

    return signals, files_loaded

# ── Output printer ─────────────────────────────────────────────────────────────
def print_result(result: dict, source_label: str, scenario: str | None = None):
    state     = result.get("state", "UNKNOWN")
    reasons   = result.get("reason", [])
    evidence  = result.get("evidence", [])
    service   = result.get("service") or "Unknown Service"
    colour    = STATE_COLOURS.get(state, CYAN)

    # Format evaluated_at — strip microseconds for clean display
    raw_ts = result.get("evaluated_at", "")
    try:
        evaluated = datetime.fromisoformat(raw_ts).strftime("%Y-%m-%d %H:%M:%S UTC")
    except Exception:
        evaluated = raw_ts

    # Build summary from reason list
    summary = reasons[-1] if reasons else "No summary available."

    print(f"\n{DIVIDER}")
    print(f"  {BOLD}OSF — Operational State Framework{RESET}")
    print(f"{DIVIDER}")
    print(f"  {DIM}Source    :{RESET} {source_label}")
    print(f"  {DIM}Service   :{RESET} {service}")
    print(f"  {DIM}Evaluated :{RESET} {evaluated}")
    print(f"{DIVIDER}")
    print(f"  {BOLD}STATE     : {colour}{state}{RESET}")
    print(f"{DIVIDER}")
    if evidence:
        print(f"  {BOLD}SUMMARY{RESET}")
        print(f"  {summary}")
        print(f"\n  {BOLD}EVIDENCE{RESET}")
        for sig in evidence:
            sev   = sig.get("severity", "INFO")
            desc  = sig.get("description", str(sig))
            src   = sig.get("source", "")
            trend = sig.get("trend", "")
            sev_colour = (RED    if sev == "CRITICAL" else
                          YELLOW if sev == "HIGH"     else
                          CYAN   if sev == "MEDIUM"   else DIM)
            src_str   = f" ({src})"   if src   else ""
            trend_str = f" [{trend}]" if trend else ""
            print(f"  → {sev_colour}[{sev}]{RESET} {desc}{DIM}{src_str}{trend_str}{RESET}")
    elif state == "STABLE" and scenario:
        print(f"  {GREEN}All signals below degradation threshold. Service operating normally.{RESET}")
    else:
        print(f"  {DIM}No active signals within the 15-minute correlation window.{RESET}")
        print(f"  {DIM}Signal files loaded but timestamps are outside the evaluation range.{RESET}")
        print(f"\n  {DIM}Tip: run  python demo.py --scenario at-risk  to see a live demo.{RESET}")

    print(f"{DIVIDER}\n")

# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    scenario = None

    args = sys.argv[1:]
    if "--scenario" in args:
        idx = args.index("--scenario")
        if idx + 1 < len(args):
            scenario = args[idx + 1].lower()
        else:
            print(f"  {RED}Error: --scenario requires a value.{RESET}")
            print(f"  Choose: {list(SCENARIOS.keys())}")
            sys.exit(1)

    if scenario:
        if scenario not in SCENARIOS:
            print(f"  {RED}Unknown scenario: '{scenario}'{RESET}")
            print(f"  Available: {', '.join(SCENARIOS.keys())}")
            sys.exit(1)
        signals      = SCENARIOS[scenario]
        source_label = f"Built-in scenario: {scenario}"
        print(f"\n  Running scenario: {BOLD}{scenario.upper()}{RESET}")
    else:
        print(f"\n  Loading signals from: {OUTPUT_DIR}")
        signals, files = load_all_signals(OUTPUT_DIR)
        source_label   = f"Files: {', '.join(files)}" if files else "No files found"
        if not signals:
            print(f"  {YELLOW}No signals found — try: python demo.py --scenario at-risk{RESET}")
            sys.exit(1)
        print(f"  Loaded {BOLD}{len(signals)}{RESET} signals from {len(files)} file(s)")

    result = determine_service_state(signals)
    print_result(result, source_label, scenario)


if __name__ == "__main__":
    main()