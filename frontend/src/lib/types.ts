export enum Domain {
    EXPERIENCE = "EXPERIENCE",
    PERFORMANCE = "PERFORMANCE",
    HEALTH = "HEALTH",
    FAILURE = "FAILURE",
    IMPACT = "IMPACT",
    CHANGE = "CHANGE",
}

export enum SignalType {
    CRASH_RATE = "CRASH_RATE",
    RESPONSE_DELAY = "RESPONSE_DELAY",
    SESSION_FAILURE = "SESSION_FAILURE",
    EXPERIENCE_SCORE = "EXPERIENCE_SCORE",
    LATENCY = "LATENCY",
    ERROR_RATE = "ERROR_RATE",
    THROUGHPUT = "THROUGHPUT",
    TIMEOUT = "TIMEOUT",
    CPU_PRESSURE = "CPU_PRESSURE",
    MEMORY_PRESSURE = "MEMORY_PRESSURE",
    DISK_PRESSURE = "DISK_PRESSURE",
    RESOURCE_SATURATION = "RESOURCE_SATURATION",
    APP_CRASH = "APP_CRASH",
    OS_CRASH = "OS_CRASH",
    SERVICE_RESTART = "SERVICE_RESTART",
    ERROR_BURST = "ERROR_BURST",
    TICKET_SPIKE = "TICKET_SPIKE",
    SLA_RISK = "SLA_RISK",
    USER_COMPLAINT = "USER_COMPLAINT",
    PATCH_APPLIED = "PATCH_APPLIED",
    CONFIG_CHANGE = "CONFIG_CHANGE",
    DEPLOYMENT = "DEPLOYMENT",
    VERSION_CHANGE = "VERSION_CHANGE",
}

export enum Severity {
    INFO = "INFO",
    LOW = "LOW",
    MEDIUM = "MEDIUM",
    HIGH = "HIGH",
    CRITICAL = "CRITICAL",
}

export enum Trend {
    UP = "UP",
    DOWN = "DOWN",
    FLAT = "FLAT",
    UNKNOWN = "UNKNOWN",
}

export enum Confidence {
    LOW = "LOW",
    MEDIUM = "MEDIUM",
    HIGH = "HIGH",
}

export interface Signal {
    signal_id: string;
    timestamp: string;
    service: string;
    domain: Domain;
    signal_type: SignalType;
    severity: Severity;
    trend: Trend;
    confidence: Confidence;
    source: string;
    description: string;
}

export interface StateResult {
    service: string | null;
    state: "STABLE" | "DEGRADED" | "AT-RISK";
    evaluated_at: string;
    evidence: Signal[];
    reason: string[];
}

export interface StreamResponse {
    mode: string;
    source: string;
    confidence: string;
    data: StateResult;
}
