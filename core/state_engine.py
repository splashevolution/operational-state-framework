"""
OSF State Engine

Purpose:
- Consume OSF-compliant signals
- Correlate signals over time
- Determine the current operational state of a service

Design principles:
- Deterministic and explainable
- No tool-specific logic
- No side effects (pure computation)
- Audit-friendly and testable
"""

from datetime import datetime, timedelta, timezone
from collections import defaultdict
from typing import List, Dict, Any


# -----------------------------
# Canonical OSF States
# -----------------------------
STATE_STABLE = "STABLE"
STATE_DEGRADED = "DEGRADED"
STATE_AT_RISK = "AT-RISK"

VALID_STATES = {STATE_STABLE, STATE_DEGRADED, STATE_AT_RISK}


# -----------------------------
# Configuration (explicit & auditable)
# -----------------------------

# Time window used for correlation
CORRELATION_WINDOW_MINUTES = 15

# Severity thresholds
DEGRADED_SEVERITIES = {"MEDIUM", "HIGH"}
AT_RISK_SEVERITIES = {"HIGH", "CRITICAL"}

# Domains considered critical for escalation
CRITICAL_DOMAINS = {"EXPERIENCE", "PERFORMANCE", "FAILURE", "IMPACT"}


# -----------------------------
# Helper functions
# -----------------------------
def parse_time(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def within_window(reference: datetime, candidate: datetime, window_minutes: int) -> bool:
    return abs(reference - candidate) <= timedelta(minutes=window_minutes)


# -----------------------------
# Core State Engine
# -----------------------------
def determine_service_state(
    signals: List[Dict[str, Any]],
    as_of: datetime | None = None
) -> Dict[str, Any]:
    """
    Determine the operational state of a service based on OSF signals.

    Input:
        signals: List of OSF signal objects (schema-compliant)
        as_of: Optional evaluation time (defaults to now)

    Output:
        {
            "service": str,
            "state": STABLE | DEGRADED | AT-RISK,
            "evaluated_at": ISO timestamp,
            "evidence": [list of signals contributing to the state],
            "reason": [human-readable explanations]
        }
    """

    if not signals:
        return {
            "service": None,
            "state": STATE_STABLE,
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
            "evidence": [],
            "reason": ["No signals present"]
        }

    as_of = as_of or datetime.now(timezone.utc)

    # ---- Group signals by service ----
    services = defaultdict(list)
    for signal in signals:
        services[signal["service"]].append(signal)

    # ---- For now, evaluate one service at a time ----
    # (OSF supports multi-service, but this keeps the engine simple and auditable)
    service, service_signals = next(iter(services.items()))

    # ---- Filter signals within correlation window ----
    active_signals = []
    for signal in service_signals:
        signal_time = parse_time(signal["timestamp"])
        if within_window(as_of, signal_time, CORRELATION_WINDOW_MINUTES):
            active_signals.append(signal)

    if not active_signals:
        return {
            "service": service,
            "state": STATE_STABLE,
            "evaluated_at": as_of.isoformat(),
            "evidence": [],
            "reason": ["No recent signals within correlation window"]
        }

    # ---- Analyze signals ----
    domains_triggered = set()
    degraded_evidence = []
    at_risk_evidence = []

    for signal in active_signals:
        severity = signal["severity"]
        domain = signal["domain"]

        if severity in DEGRADED_SEVERITIES:
            degraded_evidence.append(signal)
            domains_triggered.add(domain)

        if severity in AT_RISK_SEVERITIES and domain in CRITICAL_DOMAINS:
            at_risk_evidence.append(signal)
            domains_triggered.add(domain)

    # ---- Determine state ----
    if len(at_risk_evidence) >= 2:
        state = STATE_AT_RISK
        evidence = at_risk_evidence
        reason = _build_reason(evidence, state)

    elif degraded_evidence:
        state = STATE_DEGRADED
        evidence = degraded_evidence
        reason = _build_reason(evidence, state)

    else:
        state = STATE_STABLE
        evidence = []
        reason = ["Signals present but below degradation threshold"]

    return {
        "service": service,
        "state": state,
        "evaluated_at": as_of.isoformat(),
        "evidence": evidence,
        "reason": reason
    }


# -----------------------------
# Reason builder (explainability)
# -----------------------------
def _build_reason(evidence: List[Dict[str, Any]], state: str) -> List[str]:
    reasons = []

    for signal in evidence:
        reasons.append(
            f"{signal['domain']} signal "
            f"({signal['signal_type']}) "
            f"severity {signal['severity']} "
            f"trend {signal['trend']}"
        )

    if state == STATE_AT_RISK:
        reasons.append("Multiple high-severity signals correlated across domains")

    if state == STATE_DEGRADED:
        reasons.append("Sustained abnormal behavior detected")

    return reasons
