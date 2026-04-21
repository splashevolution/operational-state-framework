import uuid
import math
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple
from src.schema.models import BaseSignal, Domain, SignalType

class FactBuilder:
    """
    Calculates objective metrics and emits BaseSignals based on numeric thresholds.
    """
    
    # Static Configuration-defined thresholds (simulated)
    # Using tuple keys to match processor output
    THRESHOLDS = {
        ("payment-service", "POST /charge"): {
            "p95_latency_ms": 500.0, # 500ms
        }
    }

    def _percentile(self, sorted_vals: List[float], p: float) -> float:
        """
        Deterministic, nearest-rank percentile calculation.
        """
        if not sorted_vals:
            return 0.0
        # Rank calculation: ceil(p * N)
        # We subtract 1 because list indices are 0-based
        k = max(0, math.ceil(p * len(sorted_vals)) - 1)
        return sorted_vals[k]

    def compute_facts(self, windows: Dict[int, Dict[Tuple[str, str], List[Dict[str, Any]]]], window_size_seconds: int) -> List[BaseSignal]:
        signals = []
        
        for window_start, groups in windows.items():
            for group_key, spans in groups.items():
                # Unpack structured key
                service, span_name = group_key
                
                # 1. Calculate Latency (P50, P95)
                durations_ms = []
                for span in spans:
                    start = int(span.get("startTimeUnixNano", 0))
                    end = int(span.get("endTimeUnixNano", 0))
                    # Duration validation could happen here too
                    if end > start:
                        duration_ms = (end - start) / 1e6
                        durations_ms.append(duration_ms)
                
                if not durations_ms:
                    continue
                    
                durations_ms.sort()
                count = len(durations_ms)
                
                # Deterministic percentile calculation
                p50 = self._percentile(durations_ms, 0.50)
                p95 = self._percentile(durations_ms, 0.95)
                
                # Check thresholds
                threshold_config = self.THRESHOLDS.get(group_key)
                if threshold_config:
                    threshold_ms = threshold_config.get("p95_latency_ms")
                    if threshold_ms and p95 > threshold_ms:
                        # Emit Signal
                        sig = BaseSignal(
                            signal_id=str(uuid.uuid4()),
                            timestamp=datetime.fromtimestamp(window_start + window_size_seconds, timezone.utc).isoformat(), # End of window
                            service=service,
                            domain=Domain.PERFORMANCE,
                            signal_type=SignalType.LATENCY,
                            source="osf-trace-adapter",
                            description=f"Observed p95 latency {p95:.2f}ms exceeded configured bound {threshold_ms}ms",
                            measurements={
                                "p95_latency_ms": p95,
                                "p50_latency_ms": p50,
                                "span_count": float(count),
                                "threshold_ms": threshold_ms
                            },
                            metadata={
                                "window_duration": f"{window_size_seconds}s",
                                "span_name": span_name,
                                "trace_ids_sample": [s.get("traceId") for s in spans[:5]]
                            }
                        )
                        signals.append(sig)
                        
        return signals
