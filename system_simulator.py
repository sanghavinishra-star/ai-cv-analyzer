"""
System Design Architecture Engine & Distributed Pipeline Simulator.
Models enterprise resume processing at scale (10 to 10,000 QPS) with microservices,
asynchronous message brokers, vector databases, Redis caching, and K8s workers.
"""
import time
import uuid
from typing import Dict, List, Any
from app.schemas.system_design_schemas import (
    ArchitectureHop,
    ArchitectureWhitepaper,
    MicroserviceNode,
    SimulationMetrics,
    SimulationRequest,
    SimulationResponse,
)

class SystemSimulatorService:
    def __init__(self):
        # 10 core microservice nodes in the distributed pipeline
        self.nodes: List[MicroserviceNode] = [
            MicroserviceNode(
                id="edge_gateway",
                name="Cloudflare Edge WAF & CDN",
                category="Gateway",
                technology="Cloudflare Workers / Envoy",
                description="Performs TLS termination, DDoS mitigation, and global token bucket rate limiting.",
                typical_latency_ms=12.0,
                scalability_type="Distributed Anycast Edge"
            ),
            MicroserviceNode(
                id="api_gateway",
                name="Enterprise API Gateway",
                category="Gateway",
                technology="Kong Gateway / Envoy Proxy",
                description="Validates JWT session credentials, decrypts payloads, and handles path routing to internal VPC.",
                typical_latency_ms=6.0,
                scalability_type="Horizontal Pod Autoscaling (HPA)"
            ),
            MicroserviceNode(
                id="ingestion_service",
                name="Resume Ingestion Service",
                category="Worker",
                technology="FastAPI (Async I/O)",
                description="Validates multipart file streams, enforces MIME checks, and uploads raw binaries to S3/MinIO.",
                typical_latency_ms=18.0,
                scalability_type="Horizontal Pod Autoscaling"
            ),
            MicroserviceNode(
                id="object_storage",
                name="Distributed Object Storage",
                category="Storage",
                technology="AWS S3 / MinIO Distributed",
                description="Stores raw immutable PDF/DOCX resume files with multi-region replication and SSE-KMS encryption.",
                typical_latency_ms=25.0,
                scalability_type="Distributed Multi-Region"
            ),
            MicroserviceNode(
                id="message_broker",
                name="Message Broker & Event Bus",
                category="Queue",
                technology="Apache Kafka / RabbitMQ Cluster",
                description="Buffers incoming parsing tasks on 'cv.ingest.v1' topic with 3x replication and dead-letter queues.",
                typical_latency_ms=4.0,
                scalability_type="Distributed Partitioning (16 Partitions)"
            ),
            MicroserviceNode(
                id="parser_workers",
                name="OCR & Parser Worker Cluster",
                category="Worker",
                technology="Celery / Python Workers (K8s)",
                description="Pulls tasks from Kafka, executes PyPDF extraction and OCR segmentation for scanned applications.",
                typical_latency_ms=55.0,
                scalability_type="Kubernetes HPA (Autoscaling on Queue Lag)"
            ),
            MicroserviceNode(
                id="vector_db",
                name="Semantic Vector Database",
                category="AI Engine",
                technology="pgvector / ChromaDB / Pinecone",
                description="Indexes 1536-dimensional candidate embeddings for low-latency HNSW cosine similarity search against job specs.",
                typical_latency_ms=42.0,
                scalability_type="Horizontal Sharding with Read Replicas"
            ),
            MicroserviceNode(
                id="ai_scoring_engine",
                name="ATS & Anomaly Detector Engine",
                category="AI Engine",
                technology="FastAPI + Scikit-Learn / LLM Guardrails",
                description="Executes multi-dimensional scoring, keyword stuffing detection, and Google XYZ optimization.",
                typical_latency_ms=38.0,
                scalability_type="Horizontal Pod Autoscaling"
            ),
            MicroserviceNode(
                id="redis_cache",
                name="Distributed Cache Layer",
                category="Cache",
                technology="Redis 7.2 Cluster (Multi-AZ)",
                description="Caches parsed resumes, hot JD embeddings, and recruiter search queries with 24h TTL (92% hit rate).",
                typical_latency_ms=2.5,
                scalability_type="Redis Cluster Sharding (Master-Replica)"
            ),
            MicroserviceNode(
                id="postgres_db",
                name="Relational Primary Database",
                category="Storage",
                technology="PostgreSQL 16 (Primary-Replica)",
                description="Stores ACID candidate records, application history, recruiter audit logs, and ATS score metrics.",
                typical_latency_ms=14.0,
                scalability_type="Primary + Read Replicas with Connection Pooling (PgBouncer)"
            ),
            MicroserviceNode(
                id="realtime_stream",
                name="Real-time Notification Stream",
                category="Gateway",
                technology="WebSockets / Server-Sent Events (SSE)",
                description="Pushes live parsing progress, queue position, and completion events to recruiter UI in real-time.",
                typical_latency_ms=3.0,
                scalability_type="Stateful WebSocket Gateway Cluster"
            )
        ]

    def get_architecture_overview(self) -> Dict[str, Any]:
        """Return full architecture specification for the system design UI."""
        return {
            "title": "TalentPulse Distributed System Architecture",
            "throughput_capacity": "15,000 Resumes / Hour (Autoscaling to 50K)",
            "nodes": [n.model_dump() for n in self.nodes],
            "whitepaper": self.get_whitepaper().model_dump()
        }

    def simulate_pipeline_run(self, req: SimulationRequest) -> SimulationResponse:
        """
        Simulate an end-to-end distributed transaction through the microservices.
        Calculates realistic latency, queue backpressure, and bottleneck analysis based on QPS and worker pool.
        """
        trace_id = f"trace-{uuid.uuid4().hex[:12]}"
        hops: List[ArchitectureHop] = []
        step = 1

        # Hop 1: Client -> Cloudflare Edge
        edge_lat = round(8.0 + (req.qps * 0.005), 1)
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Client Web / Recruiter ATS",
            target_node="Cloudflare Edge WAF",
            protocol="HTTPS / HTTP/3 (TLS 1.3)",
            description="TLS termination, Rate-Limiting token bucket check (passed), and geographic geo-routing.",
            latency_ms=edge_lat,
            data_payload=f"Multipart upload ({req.doc_format.upper()}, ~120KB)"
        ))
        step += 1

        # Hop 2: Edge -> API Gateway
        gw_lat = round(4.0 + (req.qps * 0.002), 1)
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Cloudflare Edge WAF",
            target_node="Enterprise API Gateway (Kong)",
            protocol="mTLS / Envoy Proxy",
            description="JWT bearer token verification, HMAC request signature check, and VPC ingress forwarding.",
            latency_ms=gw_lat,
            data_payload="Decrypted HTTP Headers & Auth Claim"
        ))
        step += 1

        # Hop 3: API Gateway -> Redis Cache Lookup
        cache_hit = req.cache_enabled and (req.qps < 800)  # High hit rate under steady state
        cache_lat = 2.2
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Enterprise API Gateway",
            target_node="Redis 7.2 Cluster",
            protocol="Redis RESP3 Protocol",
            description="Check for deduplicated document hash in cache: " + ("CACHE HIT (Returning warm cached scores)" if cache_hit else "CACHE MISS (Forwarding to pipeline)"),
            latency_ms=cache_lat,
            data_payload="SHA-256 Hash Key Check"
        ))
        step += 1

        if cache_hit:
            # Short-circuit on cache hit!
            total_lat = edge_lat + gw_lat + cache_lat
            p50 = total_lat
            p95 = total_lat * 1.25
            p99 = total_lat * 1.55
            metrics = SimulationMetrics(
                p50_latency_ms=round(p50, 1),
                p95_latency_ms=round(p95, 1),
                p99_latency_ms=round(p99, 1),
                cache_hit_rate_pct=91.4,
                cpu_utilization_pct=round(min(90.0, 12.0 + (req.qps * 0.02)), 1),
                memory_utilization_mb=480.0,
                queue_backpressure_count=0,
                recommended_workers=req.worker_pool_size,
                bottleneck_component="None (Cached Fast-Path Served)",
                bottleneck_mitigation="System operating in optimal warm-cache state with sub-30ms response time."
            )
            return SimulationResponse(
                trace_id=trace_id,
                total_pipeline_latency_ms=round(total_lat, 1),
                cache_hit=True,
                pipeline_trace=hops,
                system_metrics=metrics,
                microservices=self.nodes,
                timestamp=time.strftime("%Y-%m-%d %H:%M:%S UTC")
            )

        # Full asynchronous microservices pipeline flow
        # Hop 4: Ingestion Service -> S3
        s3_lat = 24.5
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Resume Ingestion Service",
            target_node="AWS S3 Object Storage",
            protocol="HTTPS / AWS SDK v2",
            description="Upload immutable resume binary with SSE-KMS customer-managed encryption key.",
            latency_ms=s3_lat,
            data_payload="s3://talentpulse-resumes/2026/09/app_uuid.pdf"
        ))
        step += 1

        # Hop 5: Ingestion Service -> Kafka Message Broker
        kafka_lat = 3.5
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Resume Ingestion Service",
            target_node="Apache Kafka Event Bus",
            protocol="TCP / Kafka Binary Protocol",
            description="Publish 'ResumeUploadedEvent' to topic 'cv.ingestion.raw' with partition key = candidate_id.",
            latency_ms=kafka_lat,
            data_payload="Kafka Event Envelope {s3_uri, candidate_id, ts}"
        ))
        step += 1

        # Hop 6: Queue Wait & Worker Pool Execution
        # Worker throughput: each worker can process ~25 resumes/sec
        worker_capacity = req.worker_pool_size * 25
        queue_wait = max(1.0, round(((req.qps - worker_capacity) / max(1, req.worker_pool_size)) * 8, 1)) if req.qps > worker_capacity else 2.5
        parse_lat = 48.0 + queue_wait
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Apache Kafka Event Bus",
            target_node="Celery / K8s Parser Workers",
            protocol="AMQP / Event Consumer",
            description=f"Worker pulled event from partition. Executed PyPDF text extraction & regex section segmentation. (Queue lag: {queue_wait}ms)",
            latency_ms=parse_lat,
            data_payload="Parsed JSON AST (Contact, Experience, Skills)"
        ))
        step += 1

        # Hop 7: Parser -> Vector DB Indexer
        vec_lat = 36.0
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Celery / K8s Parser Workers",
            target_node="Semantic Vector DB (pgvector)",
            protocol="gRPC / Vector Embedding Stream",
            description="Generated 1536-dim candidate embedding vector; performed HNSW nearest-neighbor search against Job Spec.",
            latency_ms=vec_lat,
            data_payload="Float32 Embedding Vector [1536 dims]"
        ))
        step += 1

        # Hop 8: AI Anomaly & ATS Scorer
        scorer_lat = 28.0
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Celery / K8s Parser Workers",
            target_node="ATS & Anomaly Detector Engine",
            protocol="Internal REST / IPC",
            description="Executed multi-factor ATS scoring, keyword stuffing z-score analysis, and Google XYZ optimization.",
            latency_ms=scorer_lat,
            data_payload="Final ATS Evaluation & Anomaly Flags Object"
        ))
        step += 1

        # Hop 9: Write to Redis & PostgreSQL
        db_lat = 14.2
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="ATS & Anomaly Detector Engine",
            target_node="PostgreSQL 16 & Redis Cluster",
            protocol="PgWire / Redis RESP3",
            description="Dual-write: ACID persistence to Postgres 'resumes' table + warm Redis cache entry with 24h TTL.",
            latency_ms=db_lat,
            data_payload="SQL INSERT INTO resumes ... + SETEX cv:id:scores"
        ))
        step += 1

        # Hop 10: WebSocket Notification to Client
        ws_lat = 3.8
        hops.append(ArchitectureHop(
            step_number=step,
            source_node="Notification Gateway",
            target_node="Recruiter Web Application",
            protocol="WSS (WebSockets Secure)",
            description="Streamed real-time completion payload and ATS scores to client dashboard without HTTP polling.",
            latency_ms=ws_lat,
            data_payload="WebSocket Frame: 'ANALYSIS_COMPLETE'"
        ))

        total_lat = sum(h.latency_ms for h in hops)
        p50 = total_lat
        p95 = round(total_lat * 1.35, 1)
        p99 = round(total_lat * 1.85, 1)

        # Backpressure and worker recommendation
        backpressure = max(0, int((req.qps - worker_capacity) * 1.8))
        needed_workers = max(2, int(req.qps / 20) + 1)
        cpu_util = min(99.0, max(15.0, (req.qps / worker_capacity) * 75.0))

        if req.qps > worker_capacity:
            bottleneck = "K8s Parser Worker Pool (Queue Lag)"
            mitigation = f"Worker saturation detected. Autoscale Celery/K8s pods from {req.worker_pool_size} to {needed_workers} via Kubernetes Horizontal Pod Autoscaler (HPA)."
        elif req.qps > 3000:
            bottleneck = "Vector DB Embedding Engine"
            mitigation = "High QPS embedding load. Implement vector quantization (IVF-PQ) and read-replica sharding."
        else:
            bottleneck = "None (System Healthy)"
            mitigation = "All microservices operating well within latency SLOs (P99 < 350ms)."

        metrics = SimulationMetrics(
            p50_latency_ms=round(p50, 1),
            p95_latency_ms=p95,
            p99_latency_ms=p99,
            cache_hit_rate_pct=12.5,  # Cold pipeline run
            cpu_utilization_pct=round(cpu_util, 1),
            memory_utilization_mb=round(380.0 + (req.qps * 0.4), 1),
            queue_backpressure_count=backpressure,
            recommended_workers=needed_workers,
            bottleneck_component=bottleneck,
            bottleneck_mitigation=mitigation
        )

        return SimulationResponse(
            trace_id=trace_id,
            total_pipeline_latency_ms=round(total_lat, 1),
            cache_hit=False,
            pipeline_trace=hops,
            system_metrics=metrics,
            microservices=self.nodes,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S UTC")
        )

    def get_whitepaper(self) -> ArchitectureWhitepaper:
        """Return comprehensive system design whitepaper and technical trade-offs."""
        return ArchitectureWhitepaper(
            title="TalentPulse: Architecture & Distributed Systems Whitepaper",
            abstract="TalentPulse is an event-driven, microservices-based distributed platform designed for enterprise CV ingestion, ATS scoring, and application fraud detection. It handles bursty hiring cycles with guaranteed zero-drop durability and sub-200ms cached query latencies.",
            scalability_analysis={
                "horizontal_scaling": "Stateless API Gateways and Ingestion microservices scale horizontally behind AWS ALB / Cloudflare Anycast.",
                "event_driven_decoupling": "Incoming resumes are pushed into Apache Kafka / RabbitMQ to insulate backend workers from sudden spikes in applicant volume.",
                "hpa_metrics": "Worker pods autoscale based on Prometheus metrics tracking Kafka consumer lag and queue depth rather than raw CPU utilization.",
                "rate_limiting": "Distributed Token Bucket algorithm implemented in Redis to prevent spamming and DoS attempts on parser workers."
            },
            database_design={
                "relational_storage": "PostgreSQL 16 with B-Tree indexes on candidate_id, email, and created_at. Sharded by recruiter tenant_id.",
                "vector_storage": "pgvector / ChromaDB storing 1536-dimensional OpenAI / HuggingFace text-embedding-3 vectors indexed with HNSW (Hierarchical Navigable Small World) for cosine similarity.",
                "cache_tier": "Redis 7.2 cluster with Cache-Aside pattern. Key: 'cv:{doc_hash}:analysis', TTL 24 Hours. Write-Through on candidate profile edits."
            },
            tradeoffs=[
                {
                    "decision": "Asynchronous Message Queue vs Synchronous HTTP REST",
                    "tradeoff": "Asynchronous processing introduces slight queue wait latency (~20ms) but provides 100% fault-isolation: slow OCR on a 20-page document never blocks other candidate submissions."
                },
                {
                    "decision": "Vector Cosine Similarity vs Pure Keyword Matching (BM25)",
                    "tradeoff": "Vector embeddings capture semantic context (e.g. knowing 'K8s' relates to 'Container Orchestration') but require higher compute (~35ms). We hybridize: TF-IDF for instant lexical scoring + Vector embeddings for semantic ranking."
                },
                {
                    "decision": "PostgreSQL pgvector vs Dedicated Vector DB (Pinecone/Milvus)",
                    "tradeoff": "pgvector keeps candidate metadata and vector embeddings in a single ACID transaction boundary, eliminating dual-write sync anomalies while easily handling up to 10M vectors."
                }
            ],
            failure_scenarios_and_resilience=[
                {
                    "scenario": "Worker Pod Crash mid-parsing",
                    "resilience": "Kafka consumer offset is only committed after successful database write. If a worker pod crashes, the message broker re-delivers the job to an active worker within 5 seconds."
                },
                {
                    "scenario": "Redis Cache Cluster Outage",
                    "resilience": "Circuit breaker gracefully falls back to PostgreSQL primary database. Reads continue with a 15-25ms latency increase without user-facing downtime."
                },
                {
                    "scenario": "Sudden 10x Application Traffic Surge (e.g. Campus Hiring Launch)",
                    "resilience": "Kafka message partitions absorb up to 100,000 pending jobs in queue. K8s KEDA / HPA dynamically spins up up to 64 Celery parsing workers within 90 seconds."
                }
            ]
        )

system_simulator = SystemSimulatorService()
