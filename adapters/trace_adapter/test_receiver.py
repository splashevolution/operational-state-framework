import requests
import json
import time
import sys

BASE_URL = "http://localhost:8001"

# -------------------------------------------------------------------------
# IMPORTANT CLARIFICATIONS
# 1. Payload Format: This test uses a simplified OTLP-JSON payload for 
#    ingestion verification only. Real collectors may use Protobuf.
# 2. Timestamps: Timestamps are static and used only to verify parsing, 
#    not windowing correctness.
# 3. Success Criteria: Success is defined as correct span count and 
#    schema parsing, not semantic validation.
# -------------------------------------------------------------------------

SAMPLE_OTLP_PAYLOAD = {
  "resourceSpans": [
    {
      "resource": {
        "attributes": [
          {"key": "service.name", "value": {"stringValue": "payment-service"}}
        ]
      },
      "scopeSpans": [
        {
          "scope": {"name": "test-scope"},
          "spans": [
            # Span diversity is intentional to validate multi-kind parsing.
            {
              "traceId": "5b8aa5a2d2c872e8321cf37308d69df2",
              "spanId": "051581bf3cb55c13",
              "name": "POST /charge",
              "kind": 2, # SERVER
              "startTimeUnixNano": "1544712660000000000",
              "endTimeUnixNano": "1544712661000000000",
              "attributes": [
                {"key": "http.status_code", "value": {"intValue": 200}}
              ]
            },
            {
               "traceId": "5b8aa5a2d2c872e8321cf37308d69df2",
               "spanId": "051581bf3cb55c14",
               "name": "DB Query",
               "kind": 3, # CLIENT
               "startTimeUnixNano": "1544712660100000000",
               "endTimeUnixNano": "1544712660900000000"
            }
          ]
        }
      ]
    }
  ]
}

def wait_for_service(url, retries=5, delay=1):
    for i in range(retries):
        try:
            response = requests.get(f"{url}/health")
            if response.status_code == 200:
                print("Service is healthy!")
                return True
        except requests.exceptions.ConnectionError:
            pass
        print(f"Waiting for service... ({i+1}/{retries})")
        time.sleep(delay)
    return False

def test_receiver():
    print("Sending OTLP payload to /api/v1/traces...")
    try:
        response = requests.post(f"{BASE_URL}/api/v1/traces", json=SAMPLE_OTLP_PAYLOAD)
        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: Payload accepted")
            print("Response:", json.dumps(data, indent=2))
            
            # 1. Assert span count explicitly
            items_received = data.get("items_received")
            assert items_received == 2, f"Expected 2 items, got {items_received}"
            print("ASSERTION PASSED: items_received == 2")
            
        else:
            print(f"FAILED: {response.status_code} - {response.text}")
            sys.exit(1)
    except Exception as e:
        print(f"EXCEPTION: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if not wait_for_service(BASE_URL):
        print("Service failed to start.")
        sys.exit(1)
    
    test_receiver()
