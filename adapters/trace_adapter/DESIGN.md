# OSF Trace Boundary Adapter - Design Document

## 1. Executive Summary
The **OSF Trace Boundary Adapter** is a standalone service responsible for consuming raw OpenTelemetry traces (OTLP) and deriving deterministic OSF Signals. It acts as a semantic bridge between the transport layer (telemetry) and the reasoning layer (OSF Core), strictly adhering to the principle that "raw telemetry is evidence, not reasoning input."

## 2. Architecture & Positioning
*   **Pattern**: Trace-aware, signal-driven reasoning.
*   **Deployment**: Standalone service running **downstream** of the OpenTelemetry Collector.
*   **Input**: OTLP Traces (gRPC/HTTP).
*   **Output**: OSF Normalized Signals (JSON).
*   **Truth Level**: `synthetic-aligned` (Reference Demo Mode).

```mermaid
graph LR
    App[Application] -->|OTLP Traces| Collector[OTel Collector]
    Collector -->|OTLP Export| Adapter[OSF Trace Adapter]
    Adapter -->|OSF Signals| Core[OSF Core/Backend]
    Adapter -.->|Reference| Raw[Raw Traces Evidence]
```

## 3. Responsibilities & Constraints

### 3.1 Responsibilities
1.  **Ingestion**: Accept OTLP trace batches.
2.  **Windowing**: Group spans by service/endpoint into fixed time windows (e.g., 1m, 5m).
3.  **Derivation**: Calculate objective metrics (p50 latency, error rate) for the window.
4.  **Signal Emission**: Generate OSF Signals when thresholds are breached.
5.  **Evidence Linkage**: Include Trace IDs and Span IDs in signal metadata.

### 3.2 Constraints (MUST NOT)
*   Infer "Service State" (e.g., do not decide "DEGRADED").
*   Correlate across domains (e.g., do not link CPU to Latency).
*   Mutate raw traces.
*   Rank causes.

## 4. Data Contract

### 4.1 Input (OTLP Trace Span - Simplified)
We expect standard OTel Semantic Conventions.
```yaml
resource:
  service.name: "payment-service"
scope_spans:
  - spans:
      - name: "POST /charge"
        kind: SERVER
        status: { code: ERROR }
        start_time_unix_nano: ...
        end_time_unix_nano: ...
        attributes:
          http.status_code: 500
```

### 4.2 Output (OSF Signal)
```json
{
  "signal_id": "uuid",
  "timestamp": "2026-01-14T10:00:00Z",
  "service": "payment-service",
  "domain": "PERFORMANCE",
  "signal_type": "LATENCY",
  "source": "osf-trace-adapter",
  "description": "Observed p95 latency exceeded configured numeric bound",
  "measurements": {
    "p95_latency_ms": 2500,
    "baseline_ms": 500,
    "threshold_ms": 500
  },
  "metadata": {
    "window_duration": "1m",
    "span_count": 150,
    "trace_ids_sample": ["a1b2...", "c3d4..."]
  }
}
```

## 5. Processing Rules
1.  **Windowing**: Fixed windows based on span `end_time`. Logically stateless with bounded, ephemeral in-memory state.
2.  **Aggregation**:
    *   `latency`: p50, p90, p95, p99.
    *   `errors`: count / total_count.
    *   `throughput`: count / window_seconds.
3.  **Signal Emission**: Triggered when **numeric, static, configuration-defined** bounds are crossed. No semantic interpretation allowed.
4.  **Determinism**: Replaying the same trace batch must yield the same signals.

## 6. Failure Handling
*   **Schema Validation**: Drops signals that fail OSF Schema validation (Fail Secure).
*   **Backpressure**: Returns 429/503 to Collector if overloaded (preserves system stability).
*   **State**: Stateless; relies on external windowing or local ephemeral buffer.

## 7. Folder Structure
```
adapters/trace_adapter/
├── src/
│   ├── receiver/       # OTLP Ingestion (FastAPI/gRPC)
│   ├── processor/      # Windowing & Aggregation
│   ├── fact_builder/   # Metric Calculation & Signal Emission
│   └── schema/         # OSF Schema Models
├── tests/
├── main.py             # Entry point
└── requirements.txt
```

## 8. Mode Declaration
```yaml
mode:
  name: reference-demo
  truth_level: synthetic-aligned
  guarantees:
    - causally coherent
    - not production truth
```
