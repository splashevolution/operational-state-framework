from datetime import datetime
from typing import List, Optional, Any, Dict
from enum import Enum
from pydantic import BaseModel, Field

# Enums from schema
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

class Severity(str, Enum):
    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class Trend(str, Enum):
    UP = "UP"
    DOWN = "DOWN"
    FLAT = "FLAT"
    UNKNOWN = "UNKNOWN"

class Confidence(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

# Signal Model
class Signal(BaseModel):
    signal_id: str = Field(..., min_length=1, description="Globally unique identifier for the signal instance.")
    timestamp: datetime = Field(..., description="ISO-8601 timestamp indicating when the signal occurred.")
    service: str = Field(..., min_length=1, description="Logical service name associated with the signal.")
    domain: Domain = Field(..., description="Operational domain that the signal represents.")
    signal_type: SignalType = Field(..., description="Specific classification of the signal within its domain.")
    severity: Optional[Severity] = Field(None, description="OSF-normalized severity level of the signal. Optional for adapters.")
    trend: Optional[Trend] = Field(None, description="Direction of change associated with the signal over time. Optional for adapters.")
    confidence: Optional[Confidence] = Field(None, description="Confidence level indicating the reliability of the signal. Optional for adapters.")
    source: str = Field(..., min_length=1, description="Originating data source or tool that produced the signal.")
    description: str = Field(..., min_length=1, description="Human-readable explanation of the signal.")
    measurements: Optional[Dict[str, float]] = Field(None, description="Objective numeric observations.")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Contextual metadata.")

# Request Model for /evaluate
class EvaluateRequest(BaseModel):
    signals: List[Signal]

# Response Model for /evaluate and /stream
class StateResult(BaseModel):
    service: Optional[str]
    state: str
    evaluated_at: datetime
    evidence: List[Signal]
    reason: List[str]

class StreamResponse(BaseModel):
    mode: str
    source: str
    confidence: str
    data: StateResult
