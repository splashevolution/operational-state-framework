from typing import List, Dict, Any
import logging
from src.processor.window_processor import WindowProcessor
from src.fact_builder.signal_generator import FactBuilder
from src.schema.validator import SchemaValidator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TraceAdapter")

class TraceAdapterPipeline:
    def __init__(self):
        self.processor = WindowProcessor(window_size_seconds=60)
        self.builder = FactBuilder()
        self.validator = SchemaValidator()  # Auto-loads schema

    def process_batch(self, spans: List[Dict[str, Any]]):
        """
        End-to-end processing of a trace batch.
        1. Windowing
        2. Fact Generation
        3. Schema Validation
        4. Emission (Logging/Printing for demo)
        """
        if not spans:
            return

        # 1. Windowing
        try:
            windows = self.processor.process(spans)
        except ValueError as e:
            logger.error(f"Windowing failed: {e}")
            return

        # 2. Fact Generation
        # We pass window_size_seconds explicitly as required
        signals = self.builder.compute_facts(windows, self.processor.window_size_seconds)

        # 3. Validation & Emission
        for signal in signals:
            try:
                # Convert Pydantic model to dict for validation
                sig_dict = signal.model_dump(mode='json', exclude_none=True)
                
                # Enforce schema compliance
                self.validator.validate(sig_dict)
                
                # 4. Emit (Log to stdout)
                logger.info(f"OSF_SIGNAL_EMITTED: {sig_dict}")
                print(f"OSF_SIGNAL: {sig_dict}") # Ensure visibility in stdout

            except Exception as e:
                logger.error(f"Signal validation/emission failed: {e}")

# Singleton instance
pipeline = TraceAdapterPipeline()
