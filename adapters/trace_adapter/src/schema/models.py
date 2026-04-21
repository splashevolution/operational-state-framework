from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, field_validator

class Domain(str, Enum):
    EXPERIENCE = "EXPERIENCE"
    PERFORMANCE = "PERFORMANCE"
    HEALTH = "HEALTH"
    FAILURE = "FAILURE"
    IMPACT = "IMPACT"
    CHANGE = "CHANGE"

class SignalType(str, Enum):
    CRASH_RATE = "CRASH_RATE"
    RESPONSE_DELAY = "RESPONSE_DELAY"
    SESSION_FAILURE = "SESSION_FAILURE"
    EXPERIENCE_SCORE = "EXPERIENCE_SCORE"
    LATENCY = "LATENCY"
    ERROR_RATE = "ERROR_RATE"
    THROUGHPUT = "THROUGHPUT"
    TIMEOUT = "TIMEOUT"
    CPU_PRESSURE = "CPU_PRESSURE"
    MEMORY_PRESSURE = "MEMORY_PRESSURE"
    DISK_PRESSURE = "DISK_PRESSURE"
    RESOURCE_SATURATION = "RESOURCE_SATURATION"
    APP_CRASH = "APP_CRASH"
    OS_CRASH = "OS_CRASH"
    SERVICE_RESTART = "SERVICE_RESTART"
    ERROR_BURST = "ERROR_BURST"
    TICKET_SPIKE = "TICKET_SPIKE"
    SLA_RISK = "SLA_RISK"
    USER_COMPLAINT = "USER_COMPLAINT"
    PATCH_APPLIED = "PATCH_APPLIED"
    CONFIG_CHANGE = "CONFIG_CHANGE"
    DEPLOYMENT = "DEPLOYMENT"
    VERSION_CHANGE = "VERSION_CHANGE"

class BaseSignal(BaseModel):
    """
    Adapter output signal. Must NOT contain severity, trend, or confidence.
    """
    signal_id: str
    timestamp: str  # ISO-8601
    service: str
    domain: Domain
    signal_type: SignalType
    source: str
    description: str
    measurements: Dict[str, float]
    metadata: Dict[str, Any]

    # Explicitly forbid semantic fields to ensure adapter compliance
    severity: Optional[str] = None
    trend: Optional[str] = None
    confidence: Optional[str] = None

    @field_validator('severity', 'trend', 'confidence')
    @classmethod
    def forbid_semantic_fields(cls, v):
        if v is not None:
            raise ValueError("Adapters must NOT emit severity, trend, or confidence.")
        return v
