import json
import os
import jsonschema
from typing import Dict, Any

class SchemaValidator:
    """
    Validates signals against the canonical OSF Signal Schema (JSON Schema).
    """

    def __init__(self, schema_path: str = None):
        if schema_path is None:
            # Default to relative path from this file
            base_path = os.path.dirname(os.path.abspath(__file__))
            # Assuming schema is at root schema/osf-signal-schema.json relative to project root
            # Adjust path traversal based on actual location
            # Adapter location: adapters/trace_adapter/src/schema/validator.py
            # Schema location: ../../../schema/osf-signal-schema.json 
            # (adapters/trace_adapter/src/schema/ -> adapters/trace_adapter/src/ -> adapters/trace_adapter/ -> adapters/ -> root -> schema/)
            # Actually easier to pass absolute path or search relative to project root
            
            # Let's try finding it relative to the adapter source root
            # D:\Projects\Products\OSF\operational-state-framework\adapters\trace_adapter\src\schema
            project_root = os.path.abspath(os.path.join(base_path, "..", "..", "..", ".."))
            schema_path = os.path.join(project_root, "schema", "osf-signal-schema.json")

        self.schema_path = schema_path
        self._schema = self._load_schema()
        self._validator = jsonschema.Draft7Validator(self._schema)

    def _load_schema(self) -> Dict[str, Any]:
        if not os.path.exists(self.schema_path):
            raise FileNotFoundError(f"OSF Signal Schema not found at: {self.schema_path}")
        
        with open(self.schema_path, "r") as f:
            return json.load(f)

    def validate(self, signal: Dict[str, Any]) -> bool:
        """
        Validates a signal dictionary against the schema.
        Raises jsonschema.ValidationError if invalid.
        """
        self._validator.validate(signal)
        return True
