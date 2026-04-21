# OSF — Operational State Framework

**Operational State Framework (OSF)** is a compliance-first, tool-agnostic framework designed to provide **real-time visibility into the operational state of enterprise services**.

OSF correlates signals across multiple operational domains — user experience, service performance, infrastructure health, failures, business impact, and change events — to determine a clear, explainable **service-level operational state**.

The framework is intentionally designed to be:
- Deterministic (no black-box decisions)
- Read-only and non-intrusive
- Auditable and explainable
- Compatible with ISO 27001, SOC 2, and GDPR principles

OSF focuses on **clarifying the present**, not predicting the future.

**[Live Demo →](https://splashevolution.github.io/operational-state-framework/)**

---

## What OSF Is

- A **framework**, not a product or platform
- A **state determination model**, not a monitoring tool
- A **correlation discipline**, not a data lake
- A **visibility layer**, not an automation engine

OSF answers one core question:

> **"What is the current operational state of this service?"**

---

## What OSF Is NOT

OSF does **not**:

- Replace existing monitoring, observability, or security tools
- Store raw telemetry, logs, or personally identifiable information
- Perform autonomous remediation or enforcement
- Act as a system of record
- Assign blame or perform root-cause analysis

OSF **informs**. Humans decide.

---

## Core Concepts

### 1. Service-Centric View

OSF operates at the **service level**, not at the host, VM, device, or user level.
This aligns directly with SLAs, client communication, and operational accountability.

### 2. Canonical Operational States

OSF represents service condition using a small, fixed set of states:

| State | Meaning |
|-------|---------|
| **STABLE** | Operating within expected parameters |
| **DEGRADED** | Abnormal behaviour detected; limited or emerging impact |
| **AT-RISK** | High probability of service impact; immediate attention required |
| **COMPROMISED** | Security integrity suspected or confirmed *(optional)* |

### 3. Signal-Based Correlation

OSF correlates normalised signals across defined domains:

- `EXPERIENCE` — user-facing quality indicators
- `PERFORMANCE` — latency, throughput, resource utilisation
- `HEALTH` — infrastructure and dependency health
- `FAILURE` — error rates, exception counts, SLO breaches
- `IMPACT` — business and revenue-level signals
- `CHANGE` — deployments, config changes, infrastructure events

Signals are evaluated based on **severity, trend, confidence, and time persistence**.

---

## Architecture Principles

- **Tool-agnostic**: OSF logic is independent of vendor tooling
- **Adapter-based ingestion**: Each data source is mapped via a lightweight adapter
- **Schema-first design**: All inputs conform to a strict signal schema
- **Separation of concerns**:
  - Adapters ingest and normalise data
  - Core engine determines state
  - Visualisation layers display results

---

## Quickstart

### Prerequisites

- Python 3.9+
- No external dependencies — standard library only

### Run the Demo

```bash
# Clone the repository
git clone https://github.com/your-handle/operational-state-framework.git
cd operational-state-framework

# Run against live signal files in output/
python demo.py

# Run built-in scenarios (current timestamps, no file setup needed)
python demo.py --scenario stable
python demo.py --scenario degraded
python demo.py --scenario at-risk
```

### Example Output

```
───────────────────────────────────────────────────────
  OSF — Operational State Framework
───────────────────────────────────────────────────────
  Source    : Built-in scenario: at-risk
  Service   : Payment-Service
  Evaluated : 2026-04-21 11:30:00
───────────────────────────────────────────────────────
  STATE     : AT-RISK
───────────────────────────────────────────────────────
  SUMMARY
  Payment-Service shows critical operational signals.
  Immediate attention required.

  EVIDENCE
  → [critical] Database connection pool exhausted (db-monitor)
  → [high] P99 latency spike: 4200ms vs 200ms baseline (apm-tool)
  → [high] Error rate elevated: 8.3% (error-tracker)
───────────────────────────────────────────────────────
```

---

## Signal Schema

Each signal conforms to this contract:

```json
{
  "signal_id": "unique-identifier",
  "signal_type": "performance | experience | health | failure | impact | change",
  "severity": "critical | high | medium | low | info",
  "service": "your-service-name",
  "timestamp": "2026-04-21T11:00:00+00:00",
  "description": "Human-readable description of the signal",
  "source": "monitoring-tool-or-system-name",
  "metadata": {}
}
```

Drop any conforming JSON file into `output/` and `demo.py` picks it up automatically.

---

## Repository Structure

```
operational-state-framework/
├── core/
│   └── state_engine.py       # State determination and correlation logic
├── schema/
│   └── signal_schema.json    # Signal contract and enum definitions
├── adapters/
│   └── file_adapter.py       # File-based signal ingestion
├── output/
│   ├── osf-signals.json      # General operational signals
│   ├── performance.json      # Latency / throughput signals
│   ├── change.json           # Deployment and config change signals
│   ├── experience.json       # User experience signals
│   └── impact.json           # Business impact signals
├── docs/                     # Vision, principles, architecture, compliance
├── demo.py                   # CLI runner with built-in scenarios
└── README.md
```

---

## Compliance by Design

OSF is built with enterprise compliance as a non-negotiable requirement.

### GDPR
- Uses only public, anonymised, or aggregated data
- No personal or user-identifiable information
- No re-identification risk

### SOC 2
- Read-only data access
- Deterministic and explainable logic
- Full traceability of signal generation

### ISO 27001
- Least-privilege design
- Clear data flow boundaries
- No uncontrolled data persistence
- Audit-friendly structure and documentation

See `docs/compliance/` for detailed control mappings.

---

## Development Approach

OSF follows a **logic-first, evidence-driven** development approach:

1. Define schema and state model
2. Prove correctness using open and synthetic datasets
3. Validate correlation logic and noise suppression
4. Document behaviour and controls
5. Only then integrate with enterprise tooling

This ensures safety, trust, and portability across environments.

---

## Status

**Current phase:** Working prototype — core engine validated, demo operational

- ✅ Signal schema defined
- ✅ State engine implemented (STABLE / DEGRADED / AT-RISK)
- ✅ File adapter and multi-source ingestion working
- ✅ CLI demo with built-in scenarios
- 🔄 REST API wrapper (planned)
- 🔄 Frontend dashboard (planned)
- 🔄 Enterprise adapter integrations (planned)

OSF is under active development. Not intended for production use until logic correctness is formally reviewed and integration is approved.

---

## License

This framework is intended for internal and evaluative use.
License terms will be defined based on organisational policy.

---

## Acknowledgement

OSF is built with the belief that **operational clarity reduces chaos**,
and that calm, explainable systems are the foundation of reliable enterprises.