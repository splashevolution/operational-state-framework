from fastapi import APIRouter, HTTPException, Request
from typing import Dict, Any
from src.core.pipeline import pipeline

router = APIRouter()

@router.post("/v1/traces")
async def receive_traces(request: Request):
    """
    Accepts OTLP traces via HTTP (JSON content-type).
    """
    try:
        # We expect parsed JSON body
        payload = await request.json()
        
        # Extract spans (using helper from processor if available, or locally)
        # Assuming we need to flatten structure for pipeline
        spans = _extract_spans(payload)
        
        # Async handoff to pipeline (synchronous for this demo)
        pipeline.process_batch(spans)
        
        return {"status": "accepted", "items_received": len(spans)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid OTLP JSON: {str(e)}")

def _extract_spans(payload: Dict[str, Any]) -> list:
    """
    Flattens OTLP structure into a list of spans with service name injected.
    Similar to WindowProcessor.extract_spans_from_otlp but located here for ingestion.
    """
    flattened = []
    if "resourceSpans" in payload:
        for rs in payload["resourceSpans"]:
            # Extract service name from resource attributes
            service_name_val = "unknown"
            if "resource" in rs and "attributes" in rs["resource"]:
                for attr in rs["resource"]["attributes"]:
                    if attr.get("key") == "service.name" and "value" in attr:
                        val = attr["value"]
                        if "stringValue" in val:
                            service_name_val = val["stringValue"]
            
            if "scopeSpans" in rs:
                for ss in rs["scopeSpans"]:
                    if "spans" in ss:
                        for span in ss["spans"]:
                            span["service_name"] = service_name_val
                            flattened.append(span)
    return flattened
