"""
Comprehensive Unit & Integration Test Suite for TalentPulse AI.
Verifies parsing accuracy, ATS scoring precision, anomaly detection, and distributed simulation.
"""
from fastapi.testclient import TestClient
from app.main import app
from app.services.parser_service import parser_service
from app.services.ats_scorer import ats_scorer
from app.services.anomaly_detector import anomaly_detector
from app.services.ai_optimizer import ai_optimizer
from app.services.system_simulator import system_simulator
from app.schemas.system_design_schemas import SimulationRequest

client = TestClient(app)

SAMPLE_RESUME = """
Jane Doe
jane.doe@example.com | (555) 019-2834 | New York, NY
GitHub: https://github.com/janedoe-dev | LinkedIn: https://linkedin.com/in/janedoe

PROFESSIONAL SUMMARY
Senior Backend Engineer with 6+ years of experience building distributed systems in Python and Go.

EXPERIENCE
Lead Backend Engineer | StreamData Inc | 2021 – Present
• Architected real-time streaming pipeline using FastAPI, Kafka, and Redis, lowering latency by 45%.
• Deployed microservices on AWS Kubernetes (EKS), handling 25,000 requests/second with 99.99% uptime.
• Reduced AWS infrastructure spend by $180,000 annually through intelligent container auto-scaling.

Software Engineer | FinFlow Systems | 2018 – 2021
• Developed secure payment gateways processing $2.5M in daily transactions with sub-80ms response times.
• Optimized PostgreSQL query indexes, improving P99 read latency from 450ms to 40ms.

TECHNICAL SKILLS
Python, Go, FastAPI, Docker, Kubernetes, AWS, PostgreSQL, Redis, Apache Kafka, CI/CD, Microservices

EDUCATION
Bachelor of Science in Computer Science | Columbia University | 2018
"""

SAMPLE_JOB = """
We are seeking a Senior Backend Engineer to architect high-throughput microservices using Python, FastAPI, Docker, Kubernetes, and Apache Kafka.
Experience with PostgreSQL, Redis caching, AWS, and distributed systems is required.
"""

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "HEALTHY"
    assert "parser_engine" in data["modules"]

def test_parser_service():
    parsed = parser_service.parse_text(SAMPLE_RESUME)
    assert parsed.contact.email == "jane.doe@example.com"
    assert parsed.contact.github == "https://github.com/janedoe-dev"
    assert "Python" in parsed.extracted_skills
    assert "FastAPI" in parsed.extracted_skills
    assert len(parsed.all_bullet_points) >= 4

def test_ats_scorer_high_match():
    parsed = parser_service.parse_text(SAMPLE_RESUME)
    ats_breakdown, skills = ats_scorer.analyze(parsed, SAMPLE_RESUME, SAMPLE_JOB)
    # This resume is an exact match for the job spec
    assert ats_breakdown.overall_score >= 80
    assert ats_breakdown.letter_grade in ["A", "A+"]
    assert "Python" in skills.matched_skills
    assert "FastAPI" in skills.matched_skills
    assert "Apache Kafka" in skills.matched_skills or "Kafka" in skills.matched_skills

def test_anomaly_detection_catches_stuffing():
    stuffed_text = """
    Applicant Name
    test@domain.com | 555-1234
    
    EXPERIENCE
    Worked on things. Responsible for tasks. Helped team with software.
    
    SKILLS
    Python, Java, C++, JavaScript, TypeScript, React, Vue, Angular, Node, Express, FastAPI, Django, Flask, Kubernetes, Docker, AWS, Azure, GCP, Terraform, Redis, Kafka, RabbitMQ, PostgreSQL, MySQL, MongoDB, DynamoDB, Elasticsearch, Cassandra, PyTorch, TensorFlow, Scikit-Learn, Pandas, NumPy
    """
    parsed = parser_service.parse_text(stuffed_text)
    anomalies = anomaly_detector.detect_anomalies(parsed, stuffed_text)
    flag_ids = [a.id for a in anomalies]
    # Should catch either keyword stuffing, passive duty language, or metric deficit
    assert any(f in flag_ids for f in ["FLAG_KEYWORD_STUFFING", "FLAG_METRIC_DEFICIT", "FLAG_PASSIVE_LANGUAGE"])

def test_bullet_point_optimizer():
    weak_bullets = [
        "Responsible for writing the backend API code.",
        "Helped with optimizing database queries."
    ]
    optimized = ai_optimizer.optimize_bullets(weak_bullets)
    assert len(optimized) >= 1
    assert "Architected" in optimized[0].optimized or "Optimized" in optimized[0].optimized
    assert "%" in optimized[0].optimized or "latency" in optimized[0].optimized.lower()

def test_system_simulator_pipeline():
    req = SimulationRequest(qps=300, cache_enabled=False, worker_pool_size=12)
    sim_res = system_simulator.simulate_pipeline_run(req)
    assert sim_res.status == "COMPLETED"
    assert sim_res.total_pipeline_latency_ms > 0
    assert len(sim_res.pipeline_trace) >= 8
    assert sim_res.system_metrics.recommended_workers >= 2

def test_system_simulator_cache_hit():
    req = SimulationRequest(qps=200, cache_enabled=True, worker_pool_size=8)
    sim_res = system_simulator.simulate_pipeline_run(req)
    assert sim_res.cache_hit is True
    # Cached hit must be lightning fast (< 50ms)
    assert sim_res.total_pipeline_latency_ms < 50.0

def test_api_analyze_endpoint():
    response = client.post(
        "/api/v1/analyze",
        data={
            "resume_text": SAMPLE_RESUME,
            "job_description": SAMPLE_JOB,
            "target_role": "Senior Backend Engineer"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["ats_scores"]["overall_score"] >= 75
    assert len(data["skills_analysis"]["matched_skills"]) > 0
    assert len(data["bullet_optimizations"]) > 0
    assert len(data["interview_prep"]) > 0
