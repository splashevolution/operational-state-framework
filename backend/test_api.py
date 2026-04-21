import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_stream():
    print("Testing GET /stream...")
    try:
        response = requests.get(f"{BASE_URL}/stream")
        if response.status_code == 200:
            print("GET /stream SUCCESS")
            print(json.dumps(response.json(), indent=2)[:500] + "...")
        else:
            print(f"GET /stream FAILED: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"GET /stream EXCEPTION: {e}")

def test_evaluate():
    print("\nTesting POST /evaluate...")
    # Create a dummy signal payload
    payload = {
        "signals": [
            {
                "signal_id": "test-signal-1",
                "timestamp": datetime.utcnow().isoformat(),
                "service": "TestService",
                "domain": "PERFORMANCE",
                "signal_type": "LATENCY",
                "severity": "HIGH",
                "trend": "UP",
                "confidence": "HIGH",
                "source": "TestScript",
                "description": "Test latency signal"
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/evaluate", json=payload)
        if response.status_code == 200:
            print("POST /evaluate SUCCESS")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"POST /evaluate FAILED: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"POST /evaluate EXCEPTION: {e}")

if __name__ == "__main__":
    test_stream()
    test_evaluate()
