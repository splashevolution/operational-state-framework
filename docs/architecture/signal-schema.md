\# OSF Signal Schema



\## Purpose

The OSF Signal Schema defines the \*\*only permitted contract\*\* for signals entering the Operational State Framework.



It ensures:

\- Tool independence

\- Deterministic correlation

\- Auditability

\- Compliance with ISO 27001, SOC 2, and GDPR



\## Design Principles

\- No raw telemetry

\- No PII

\- Enum-based normalization

\- Human-readable explanations



\## Mandatory Fields

Each signal must include:

\- Identity (`signal\_id`)

\- Time (`timestamp`)

\- Context (`service`, `domain`, `signal\_type`)

\- Meaning (`severity`, `trend`, `confidence`)

\- Traceability (`source`)

\- Explainability (`description`)



\## Enforcement

All signals are validated using `scripts/validate\_schema.py`.

Signals that do not comply are rejected.



\## Stability

The schema is versioned and changes require:

\- Architectural Decision Record (ADR)

\- Backward compatibility review



