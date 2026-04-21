from typing import List, Dict, Any
from collections import defaultdict
import math

class WindowProcessor:
    """
    Groups spans into fixed time windows.
    Logically stateless - process() accepts a batch and returns windowed groups.
    In a real stream, this would handle buffering, but for Phase-2 we assume batch processing.
    """
    
    def __init__(self, window_size_seconds: int = 60):
        self.window_size_seconds = window_size_seconds

    def process(self, spans: List[Dict[str, Any]]) -> Dict[int, Dict[tuple, List[Dict[str, Any]]]]:
        """
        Groups spans by window_start_time (epoch seconds int) and (service, span_name).
        
        Returns:
            {
                window_start_ts: {
                    (service_name, span_name): [span_list]
                }
            }
        """
        windows = defaultdict(lambda: defaultdict(list))
        
        for span in spans:
            # End time in nanoseconds
            end_time_ns = int(span.get("endTimeUnixNano", 0))
            if end_time_ns == 0:
                # Fail loud on malformed data
                raise ValueError("Span missing endTimeUnixNano")
                
            end_time_sec = end_time_ns / 1e9
            
            # Determine window floor
            window_start = math.floor(end_time_sec / self.window_size_seconds) * self.window_size_seconds
            
            # Grouping key - Structured tuple to avoid delimiter bugs
            if "service_name" not in span:
                raise ValueError("service_name missing from span (enrichment required)")
                
            service_name = span["service_name"]
            span_name = span.get("name", "unknown")
            
            key = (service_name, span_name)
            
            windows[int(window_start)][key].append(span)
            
        return windows

    def extract_spans_from_otlp(self, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Flattens OTLP structure into a list of spans with service name injected.
        """
        flattened = []
        if "resourceSpans" in payload:
            for rs in payload["resourceSpans"]:
                # Extract service name from resource attributes
                service_name = "unknown"
                if "resource" in rs and "attributes" in rs["resource"]:
                    for attr in rs["resource"]["attributes"]:
                        if attr.get("key") == "service.name" and "value" in attr:
                            val = attr["value"]
                            if "stringValue" in val:
                                service_name = val["stringValue"]
                
                if "scopeSpans" in rs:
                    for ss in rs["scopeSpans"]:
                        if "spans" in ss:
                            for span in ss["spans"]:
                                span["service_name"] = service_name
                                flattened.append(span)
        return flattened
