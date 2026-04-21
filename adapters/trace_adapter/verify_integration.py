import requests
import json
import time
import sys

BASE_URL = "http://localhost:8001"

# Payload designed to trigger the p95 latency threshold (500ms)
# Spans: 600ms, 100ms, 200ms
# p95 of [100, 200, 600] is 600ms (index 2)
# 600ms > 500ms -> Signal should be emitted
INTEGRATION_PAYLOAD = {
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
            {
              "traceId": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
              "spanId": "bbbbbbbbbbbbbbbb",
              "name": "POST /charge",
              "kind": 2, 
              "startTimeUnixNano": "1600000000000000000", # 1600.0s
              "endTimeUnixNano":   "1600000600000000000", # 1600.6s (600ms)
              "attributes": []
            },
            {
              "traceId": "cccccccccccccccccccccccccccccccc",
              "spanId": "dddddddddddddddd",
              "name": "POST /charge",
              "kind": 2, 
              "startTimeUnixNano": "1600000000000000000", # 1600.0s
              "endTimeUnixNano":   "1600000100000000000", # 1600.1s (100ms)
              "attributes": []
            },
            {
              "traceId": "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
              "spanId": "ffffffffffffffff",
              "name": "POST /charge",
              "kind": 2, 
              "startTimeUnixNano": "1600000000000000000", # 1600.0s
              "endTimeUnixNano":   "1600000200000000000", # 1600.2s (200ms)
              "attributes": []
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

def verify_integration():
    print("Sending Integration Payload to /api/v1/traces...")
    try:
        response = requests.post(f"{BASE_URL}/api/v1/traces", json=INTEGRATION_PAYLOAD)
        if response.status_code == 200:
            data = response.json()
            print("SUCCESS: Payload accepted")
            print("Response:", json.dumps(data, indent=2))
            
            items = data.get("items_received")
            if items == 3:
                 print("ASSERTION PASSED: items_received == 3")
            else:
                 print(f"ASSERTION FAILED: items_received {items} != 3")
                 sys.exit(1)
            
            print("\nCheck the adapter logs for 'OSF_SIGNAL_EMITTED'...")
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
    
    verify_integration()
