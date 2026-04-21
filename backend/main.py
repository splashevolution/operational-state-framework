import json
import os
import sys
from datetime import datetime
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Ensure core module is in path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from core.state_engine import determine_service_state, CORRELATION_WINDOW_MINUTES
from backend.models import EvaluateRequest, StreamResponse, Signal, StateResult

app = FastAPI(title="OSF Operational Console Backend")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Adjust as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_SOURCE_PATH = os.path.join(os.path.dirname(__file__), "../output/osf-signals.json")

@app.post("/evaluate", response_model=StateResult)
def evaluate_signals(request: EvaluateRequest):
    """
    Evaluates a list of signals to determine service state.
    Enforces schema validation via Pydantic models.
    """
    # Convert Pydantic models to dicts for the state engine
    signals_data = [signal.model_dump() for signal in request.signals]
    
    # We need to handle datetime serialization if state_engine expects strings or datetimes
    # The state_engine.py parses strings: parse_time(signal["timestamp"])
    # So we should convert datetimes back to isoformat strings if needed, 
    # OR update state engine to handle datetime objects.
    # Looking at state_engine.py: 
    #   signal_time = parse_time(signal["timestamp"]) -> datetime.fromisoformat(ts)
    # So it expects strings.
    for s in signals_data:
        if isinstance(s["timestamp"], datetime):
            s["timestamp"] = s["timestamp"].isoformat()

    try:
        result = determine_service_state(signals_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    # Ensure evidence is sorted chronologically for the timeline
    # state_engine might not sort evidence, so we do it here.
    if result.get("evidence"):
        result["evidence"] = sorted(
            result["evidence"], 
            key=lambda x: datetime.fromisoformat(x["timestamp"]) if isinstance(x["timestamp"], str) else x["timestamp"]
        )

    return result

@app.get("/stream", response_model=StreamResponse)
def stream_state():
    """
    Returns the current state snapshot from the development replay source.
    """
    if not os.path.exists(DATA_SOURCE_PATH):
        raise HTTPException(status_code=404, detail="Data source not found")

    try:
        with open(DATA_SOURCE_PATH, "r") as f:
            raw_data = json.load(f)
            
        # raw_data is expected to be a list of signals
        if not isinstance(raw_data, list):
             raise HTTPException(status_code=500, detail="Invalid data source format")
             
        # Validate against schema by parsing into Pydantic models (fail loudly)
        try:
            signals = [Signal(**s) for s in raw_data]
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Data source schema mismatch: {str(e)}")

        # Convert back to dicts with string timestamps for engine
        signals_data = []
        for s in signals:
            d = s.model_dump()
            d["timestamp"] = d["timestamp"].isoformat()
            signals_data.append(d)

        engine_result = determine_service_state(signals_data)
        
        # Sort evidence
        if engine_result.get("evidence"):
            engine_result["evidence"] = sorted(
                engine_result["evidence"],
                key=lambda x: datetime.fromisoformat(x["timestamp"]) if isinstance(x["timestamp"], str) else x["timestamp"]
            )

        return {
            "mode": "replay",
            "source": "osf-signals.json",
            "confidence": "derived",
            "data": engine_result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
