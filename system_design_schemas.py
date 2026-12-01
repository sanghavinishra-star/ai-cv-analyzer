"""
Pydantic schemas for the System Design Architecture & Distributed Simulation Engine.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

class MicroserviceNode(BaseModel):
    id: str
    name: str
    category: str  # "Gateway", "Queue", "Worker", "Storage", "Cache", "AI Engine"
    technology: str
    description: str
    typical_latency_ms: float
    scalability_type: str  # "Horizontal", "Vertical", "Distributed Partitioning"

class ArchitectureHop(BaseModel):
    step_number: int
    source_node: str
    target_node: str
    protocol: str  # "HTTPS/REST", "gRPC", "AMQP", "Redis RESP", "SQL Wire"
    description: str
    latency_ms: float
    data_payload: str

class SimulationRequest(BaseModel):
    qps: int = Field(default=250, ge=10, le=10000, description="Incoming requests per second")
    cache_enabled: bool = Field(default=True, description="Enable Redis cache layer")
    worker_pool_size: int = Field(default=8, ge=1, le=128, description="Number of background parsing workers")
    doc_format: str = Field(default="pdf", description="pdf, docx, or txt")

class SimulationMetrics(BaseModel):
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    cache_hit_rate_pct: float
    cpu_utilization_pct: float
    memory_utilization_mb: float
    queue_backpressure_count: int
    recommended_workers: int
    bottleneck_component: str
    bottleneck_mitigation: str

class SimulationResponse(BaseModel):
    trace_id: str
    status: str = "COMPLETED"
    total_pipeline_latency_ms: float
    cache_hit: bool
    pipeline_trace: List[ArchitectureHop]
    system_metrics: SimulationMetrics
    microservices: List[MicroserviceNode]
    timestamp: str

class ArchitectureWhitepaper(BaseModel):
    title: str
    abstract: str
    scalability_analysis: Dict[str, Any]
    database_design: Dict[str, Any]
    tradeoffs: List[Dict[str, str]]
    failure_scenarios_and_resilience: List[Dict[str, str]]
