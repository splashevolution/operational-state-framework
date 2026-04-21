import unittest
import sys
import os

# Add parent directory to path to allow importing src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.processor.window_processor import WindowProcessor
from src.fact_builder.signal_generator import FactBuilder

class TestPhase2Determinism(unittest.TestCase):
    
    def test_windowing_and_aggregation(self):
        # 1. Setup
        processor = WindowProcessor(window_size_seconds=60)
        builder = FactBuilder()
        
        # 2. Input: Synthetic batch of spans
        # Window 1000-1060
        # Latencies: 100ms, 600ms, 200ms
        # P95 of [100, 200, 600] -> 3 items. idx = ceil(0.95*3)-1 = 3-1 = 2. Val = 600.
        # Threshold is 500. Should trigger.
        spans = [
            {
                "traceId": "t1",
                "service_name": "payment-service", 
                "name": "POST /charge",
                "startTimeUnixNano": "1000000000000", # 1000s
                "endTimeUnixNano":   "1000100000000"  # 1000.1s (+100ms)
            },
            {
                "traceId": "t2",
                "service_name": "payment-service",
                "name": "POST /charge",
                "startTimeUnixNano": "1000000000000",
                "endTimeUnixNano":   "1000600000000"  # 1000.6s (+600ms)
            },
            {
                "traceId": "t3",
                "service_name": "payment-service", 
                "name": "POST /charge",
                "startTimeUnixNano": "1000000000000",
                "endTimeUnixNano":   "1000200000000"  # 1000.2s (+200ms)
            }
        ]
        
        # 3. Process
        windows = processor.process(spans)
        
        # 4. Verify Windowing
        # Window start should be floor(1000.X / 60) * 60 = int(16.6) * 60 = 16 * 60 = 960 ?
        # Wait, 1000 / 60 = 16.666. Floor is 16. 16 * 60 = 960.
        # So spans belong to window starting at 960. Ending at 1020.
        # Windows: { 960: { ("payment-service", "POST /charge"): [...] } }
        self.assertIn(960, windows)
        self.assertEqual(len(windows[960]), 1)
        
        # 5. Build Facts
        signals = builder.compute_facts(windows, window_size_seconds=60)
        
        # 6. Verify Signals
        self.assertEqual(len(signals), 1)
        sig = signals[0]
        
        print(f"\nGenerated Signal: {sig.json()}")
        
        # Check measurements
        self.assertEqual(sig.service, "payment-service")
        self.assertEqual(sig.measurements["p95_latency_ms"], 600.0)
        self.assertEqual(sig.measurements["span_count"], 3.0)
        self.assertEqual(sig.measurements["threshold_ms"], 500.0)
        
        # Check metadata
        self.assertEqual(sig.metadata["window_duration"], "60s")
        
        # Determinism check: content must match, IDs may differ
        signals_2 = builder.compute_facts(windows, window_size_seconds=60)
        self.assertEqual(sig.measurements, signals_2[0].measurements)
        self.assertEqual(sig.service, signals_2[0].service)
        self.assertEqual(sig.signal_type, signals_2[0].signal_type)
        
        print("\nSUCCESS: Phase-2 Logic Verified")

if __name__ == '__main__':
    unittest.main()
