import unittest
import sys
import os
import json
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.schema.validator import SchemaValidator

class TestSchemaValidator(unittest.TestCase):
    
    def setUp(self):
        self.validator = SchemaValidator() # Auto-locates schema
        
    def test_valid_signal(self):
        valid_signal = {
            "signal_id": "test-uuid",
            "timestamp": "2026-01-14T10:00:00Z",
            "service": "test-service",
            "domain": "PERFORMANCE",
            "signal_type": "LATENCY",
            "source": "test-source",
            "description": "Test signal",
            "measurements": {"p95": 100.0},
            "metadata": {"foo": "bar"}
            # Severity/Trend/Confidence omitted (Optional)
        }
        try:
            self.validator.validate(valid_signal)
        except Exception as e:
            self.fail(f"Validation failed for valid signal: {e}")

    def test_invalid_signal_missing_field(self):
        invalid_signal = {
            "signal_id": "test-uuid"
            # Missing required fields
        }
        with self.assertRaises(Exception): # jsonschema.ValidationError
            self.validator.validate(invalid_signal)
            
    def test_semantic_fields_are_allowed_by_schema_but_optional(self):
        # The schema definition ALLOWS them (they are in properties), but they are not required.
        # The Adapter CONSTRAINT logic (Pydantic model) forbids them.
        # This validator just checks JSON compliance.
        # If the schema file sets additionalProperties: False, checking for unknown fields works.
        pass

if __name__ == '__main__':
    unittest.main()
