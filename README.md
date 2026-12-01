# TalentPulse AI: Enterprise CV Analyzer & Distributed System Design Suite

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Pydantic v2](https://img.shields.io/badge/pydantic-v2.6+-e92063.svg)](https://docs.pydantic.dev/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.4+-F7931E.svg?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Status](https://img.shields.io/badge/Production-Ready-emerald.svg)]()

> A full-stack AI and System Design platform for parsing, scoring, and detecting fraud or anomalies in technical resumes, complete with an interactive distributed pipeline simulator.

---

## Architecture Overview

```mermaid
flowchart TD
    Client["Client Web SPA / ATS Portal"] -->|"HTTPS / HTTP/3"| Edge["Cloudflare Anycast WAF & CDN"]
    Edge -->|"mTLS / Ingress"| Gateway["Kong API Gateway / Envoy Proxy"]
    
    Gateway -->|"Cache Check (RESP3)"| RedisCache[("Redis 7.2 Cluster<br/>(Cache-Aside, 24h TTL)")]
    
    Gateway -->|"Async File Upload"| Ingest["FastAPI Ingestion Service"]
    Ingest -->|"S3 SDK (Encrypted)"| S3[("AWS S3 / MinIO<br/>Object Storage")]
    Ingest -->|"Produce Event"| Kafka["Apache Kafka / RabbitMQ<br/>Topic: cv.ingestion.events"]
    
    Kafka -->|"Consume Task"| Workers["Celery / K8s Parser Workers<br/>(PyPDF / Tesseract OCR)"]
    
    Workers -->|"1536-dim Embedding"| VectorDB[("pgvector / ChromaDB<br/>HNSW Cosine Search")]
    Workers -->|"Anomaly & Score Request"| Scorer["ATS Scorer & Fraud Detector<br/>(TF-IDF + Heuristics + LLM)"]
    
    Scorer -->|"Persist ACID Record"| Postgres[("PostgreSQL 16 Primary<br/>Read Replicas")]
    Scorer -->|"Warm Cache Entry"| RedisCache
    Scorer -->|"Publish WSS Frame"| WebSockets["WebSocket / SSE Stream Gateway"]
    WebSockets -->|"Real-time Progress"| Client
```

---

## Key Capabilities

### 1. Multi-Format Resume Parser & AST Builder
- Extracts structured content from **PDF** (`pypdf`), **DOCX** (`python-docx`), and **TXT** files.
- Automatically isolates **Contact Information** (Name, Email, Phone, GitHub, LinkedIn, Portfolio).
- Identifies document sections: *Professional Summary*, *Work Experience*, *Education*, *Skills*, *Projects*, and *Certifications*.
- Separates individual bullet points and computes document telemetry (word count, estimated pages, metric frequency).

### 2. Multi-Dimensional ATS Scorer (Workday / Lever Simulation)
- **Technical Skills Coverage (35% Weight)**: Cross-references candidate skills against a 500+ tech taxonomy spanning Languages, Frameworks, Cloud/DevOps, Databases, AI/ML, and System Design.
- **Semantic Text Relevance (25% Weight)**: Computes TF-IDF bi-gram cosine similarity between the candidate vocabulary and the target Job Description.
- **Quantifiable Business Impact (15% Weight)**: Analyzes what percentage of bullet points contain hard metrics (percentages, dollar values, millisecond latency, QPS, team sizes).
- **Seniority & Role Alignment (15% Weight)**: Matches candidate experience and job title seniority (Junior, Mid, Senior, Lead/Staff, Director) with the role requirements.
- **ATS Format Parsability (10% Weight)**: Penalizes non-standard headers, missing contacts, or anomalous document lengths.
- Assigns Letter Grades: **A+**, **A**, **B**, **C**, or **D**.

### 3. Application Anomaly & Fraud Detector
- **Keyword Stuffing & Stacking**: Detects artificial comma-separated keyword clusters or hidden text manipulation designed to fool screening filters.
- **AI-Generated Boilerplate & Buzzwords**: Measures generic filler density (*"synergistic dynamic paradigms in a fast-paced environment"*).
- **Metric Deficit Alarm**: Flags resumes where >75% of bullet points fail to demonstrate measurable results.
- **Chronology & Timeline Inconsistencies**: Detects future years and impossible employment dates.
- **Contact & Portfolio Integrity**: Flags missing emails and missing code repositories for engineering applicants.

### 4. AI Bullet Point Optimizer & Interview Prep
- **Google X-Y-Z Formula Rewrites**: Converts passive duties (*"Responsible for writing backend code"*) into metric-driven accomplishments (*"Architected scalable RESTful API services to backend code, reducing response latency by 42% and sustaining 2,500+ requests/sec"*).
- **Tailored Interview Questions**: Generates personalized questions across:
  - *Skill Gap Defense* (probing required tech absent from the CV)
  - *System Design Challenges* (high-concurrency architecture problems tailored to the role)
  - *Technical Project Deep Dives* (STAR method probes into claimed projects)
  - *Production Incident Reliability* (post-mortem and failure response)

### 5. Interactive System Design Studio
- Live simulation of a distributed resume ingestion pipeline handling **10 to 10,000 QPS**.
- Real-time step-by-step animated packet trace across 10 microservices with millisecond latency breakdowns.
- Dynamic benchmarking metrics: **P50, P95, P99 Latency**, **Cache Hit Ratio**, **CPU Utilization**, **Queue Lag**, and **Bottleneck Mitigation / K8s HPA recommendations**.
- Architectural Whitepaper with CAP theorem analysis, database schemas, and failure recovery specifications.

---

## Directory Structure

```
ai-cv-analyzer/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI REST API & Static File Server
│   ├── config.py                   # Application Settings & Thresholds
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── cv_schemas.py           # Pydantic Schemas for CV, ATS, and Anomalies
│   │   └── system_design_schemas.py# Schemas for Nodes, Traces, and Simulation
│   ├── services/
│   │   ├── __init__.py
│   │   ├── parser_service.py       # PDF, DOCX, TXT Parsing & Section Segmentation
│   │   ├── skills_taxonomy.py      # 500+ Tech Skills Taxonomy & Alias Mapping
│   │   ├── ats_scorer.py           # Multi-Factor ATS Scoring Algorithm
│   │   ├── anomaly_detector.py     # Fraud, Keyword Stuffing & Fluff Detector
│   │   ├── ai_optimizer.py         # Google XYZ Bullet Rewriter & Interview Prep
│   │   └── system_simulator.py     # Distributed Pipeline Simulator
│   └── static/
│       ├── index.html              # Modern Dark-Themed SPA Dashboard
│       ├── css/
│       │   └── styles.css          # Glassmorphism, Animations, Print CSS
│       └── js/
│           ├── app.js              # State Management, Uploads & UI Rendering
│           └── system_design_viz.js# System Design Architecture & Trace Animator
├── samples/
│   ├── sample_senior_fullstack.txt # Strong, High-Scoring Senior Resume
│   ├── sample_keyword_stuffed.txt  # Resume with Stacking, AI Fluff & Low Metrics
│   ├── sample_junior_dev.txt       # Entry-Level Resume with Gaps
│   └── sample_jobs.json            # 4 Real-World Target Job Specifications
├── tests/
│   ├── __init__.py
│   └── test_analyzer.py            # Automated Unit & Integration Tests (100% Pass)
├── requirements.txt                # Production Dependencies
├── run.py                          # One-Click Server Launcher & Browser Opener
└── README.md                       # Comprehensive Documentation
```

---

## Quick Start Guide

### Prerequisites
- **Python 3.10+** (Tested on Python 3.13)
- No Node.js or external build tools required!

### 1. Installation
Clone or navigate to the repository directory and install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Launch the Application
Run the one-click launcher script:
```bash
python run.py
```
This performs a dependency pre-flight check, starts the Uvicorn server, and automatically opens your default browser at:
👉 **`http://127.0.0.1:8000`**

Alternatively, launch directly via Uvicorn:
```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Interactive API Documentation
- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

---

## Testing

Run the automated test suite with `pytest`:
```bash
python -m pytest tests/test_analyzer.py -v
```

All 8 tests cover:
- Health check verification
- Multi-format text parsing & contact extraction
- High-match ATS scoring
- Keyword stuffing and fraud detection
- Google XYZ bullet point optimizer
- Distributed pipeline load simulation
- Redis cache-hit short-circuit verification
- End-to-end `/api/v1/analyze` multipart endpoint

---

## API Reference

### `POST /api/v1/analyze`
Accepts `multipart/form-data`:
- `file`: (Optional) PDF, DOCX, or TXT file.
- `resume_text`: (Optional) Raw resume text if no file is uploaded.
- `job_description`: (Required) Target job requirements.
- `target_role`: (Optional) Role title.

### `POST /api/v1/analyze-text`
Accepts `application/json`:
```json
{
  "resume_text": "Alex Chen\nalex@example.com\n...",
  "job_description": "We are seeking a Senior Backend Engineer...",
  "target_role": "Senior Backend Engineer"
}
```

### `POST /api/v1/system-design/simulate`
Accepts `application/json`:
```json
{
  "qps": 250,
  "cache_enabled": true,
  "worker_pool_size": 8,
  "doc_format": "pdf"
}
```

---

## License
MIT License. Built for enterprise engineering portfolios and production recruitment workflows.
