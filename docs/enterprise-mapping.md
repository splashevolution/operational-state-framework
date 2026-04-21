\# Operational State Framework (OSF)

\## Enterprise Tool Mapping – Internal Reference



\### Purpose

This document explains how the Operational State Framework (OSF) maps

signals from common enterprise tools into a unified, explainable

operational state.



OSF does not replace existing tools.

OSF normalizes their outputs into a single operational truth.



---



\## 1. OSF Positioning in Enterprise Architecture



Traditional model:



Tool → Dashboard → Alert → Ticket → Meeting → RCA



OSF model:



Tool → Signal → State → Decision



OSF sits above tools as a correlation and interpretation layer.

It does not own data sources, remediation, or ticketing.



---



\## 2. OSF Domains and Enterprise Tool Equivalents



| OSF Domain | Meaning | Typical Enterprise Tools |

|----------|--------|--------------------------|

| EXPERIENCE | End-user perception | SysTrack, Nexthink, Aternity |

| PERFORMANCE | Application/service behavior | Datadog, AppDynamics, Elastic APM |

| CHANGE | Intentional modifications | SCCM, Intune, CI/CD pipelines |

| FAILURE | Hard faults | Windows Event Logs, Elastic Logs |

| HEALTH | Resource condition | Azure Monitor, vCenter |

| IMPACT | Business consequence | ServiceNow, Jira, ITSM |



---



\## 3. EXPERIENCE Domain Mapping (DEX)



\### OSF Signal Types

\- CRASH\_RATE

\- SESSION\_FAILURE

\- RESPONSE\_DELAY

\- EXPERIENCE\_SCORE



\### Example Tool Mappings

| Enterprise Tool | Native Metric | OSF Signal |

|---------------|--------------|------------|

| SysTrack | App Crash % | CRASH\_RATE |

| Nexthink | User Experience Score | EXPERIENCE\_SCORE |

| Aternity | App Launch Time | RESPONSE\_DELAY |



OSF treats EXPERIENCE as a first-class domain.

User pain alone does not escalate state without correlation.



---



\## 4. PERFORMANCE Domain Mapping (Observability)



\### OSF Signal Types

\- LATENCY

\- ERROR\_RATE

\- THROUGHPUT

\- TIMEOUT



\### Example Tool Mappings

| Enterprise Tool | Native Metric | OSF Signal |

|---------------|--------------|------------|

| Datadog APM | p95 Latency | LATENCY |

| Elastic APM | Error % | ERROR\_RATE |

| AppDynamics | TPS | THROUGHPUT |



Performance degradation escalates state only when sustained

or correlated with other domains.



---



\## 5. CHANGE Domain Mapping (EUC / Infra / CI-CD)



\### OSF Signal Types

\- PATCH\_APPLIED

\- CONFIG\_CHANGE

\- DEPLOYMENT

\- VERSION\_CHANGE



\### Example Tool Mappings

| Enterprise Tool | Event | OSF Signal |

|---------------|-------|------------|

| SCCM | Patch deployment | PATCH\_APPLIED |

| Intune | Policy update | CONFIG\_CHANGE |

| CI/CD | Release | DEPLOYMENT |



CHANGE signals are informational by design.

They provide context, not alerts.



---



\## 6. How OSF Correlation Works (High-Level)



OSF evaluates:

\- Signal severity

\- Time proximity

\- Cross-domain presence

\- Trend direction



Example:

A CONFIG\_CHANGE followed by rising LATENCY and CRASH\_RATE

results in an AT-RISK state.



No single tool can infer this independently.



---



\## 7. What OSF Explicitly Does NOT Do



\- Replace monitoring tools

\- Generate alerts

\- Perform remediation

\- Assign blame

\- Store raw telemetry long-term



OSF exists to clarify operational truth, not to automate action.



---



\## 8. Enterprise Value Summary



| Pain Point | OSF Contribution |

|----------|------------------|

| Alert fatigue | State-based interpretation |

| RCA delays | Timeline correlation |

| Tool silos | Vendor-neutral signals |

| Blame cycles | Evidence-based state |



---



\## 9. Adoption Strategy (Low Risk)



1\. Read-only integration

2\. Parallel evaluation (no control-plane access)

3\. Post-incident replay

4\. Gradual trust building



OSF can be adopted without changing existing workflows.



---



\## 10. Internal Ownership



OSF logic is internal intellectual property.

Only normalized state outputs are shared with stakeholders.



This ensures:

\- IP protection

\- Audit safety

\- Vendor neutrality



