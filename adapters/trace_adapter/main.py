import uvicorn
from fastapi import FastAPI
from src.receiver import otlp_receiver

app = FastAPI(title="OSF Trace Boundary Adapter", version="0.1.0")

app.include_router(otlp_receiver.router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok", "mode": "reference-demo"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
