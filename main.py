"""
Main FastAPI Application Entry Point for TalentPulse AI CV Analyzer & System Design Suite.
"""
import json
import os
import time
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.schemas.cv_schemas import FullAnalysisResponse, TextAnalysisRequest
from app.schemas.system_design_schemas import SimulationRequest, SimulationResponse
from app.services.ai_optimizer import ai_optimizer
from app.services.anomaly_detector import anomaly_detector
from app.services.ats_scorer import ats_scorer
from app.services.parser_service import parser_service
from app.services.system_simulator import system_simulator

# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Enterprise-grade AI CV/Resume Analyzer, ATS Scorer, Application Anomaly Detector, and Distributed System Design Simulator.",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for all local development origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "app" / "static"
SAMPLES_DIR = BASE_DIR / "samples"

# Mount static files directory
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/", response_class=FileResponse)
async def serve_index():
    """Serve the primary single-page application dashboard."""
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Dashboard index.html not found.")
    return FileResponse(str(index_file))

@app.get(f"{settings.API_V1_PREFIX}/health")
async def health_check():
    """Health status and service availability verification."""
    return {
        "status": "HEALTHY",
        "service": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "server_time": time.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "modules": {
            "parser_engine": "ACTIVE (PDF/DOCX/TXT)",
            "ats_scoring": "ACTIVE (TF-IDF Cosine & Skills Taxonomy)",
            "anomaly_detector": "ACTIVE (Keyword Stuffing, Fluff, Timeline)",
            "system_simulator": "ACTIVE (Distributed Microservice Pipeline)"
        }
    }

@app.get(f"{settings.API_V1_PREFIX}/samples")
async def get_samples():
    """Provide preloaded sample resumes and job specifications for 1-click evaluation."""
    samples_data = {
        "resumes": {},
        "jobs": []
    }

    # Load resumes
    senior_path = SAMPLES_DIR / "sample_senior_fullstack.txt"
    stuffed_path = SAMPLES_DIR / "sample_keyword_stuffed.txt"
    junior_path = SAMPLES_DIR / "sample_junior_dev.txt"
    jobs_path = SAMPLES_DIR / "sample_jobs.json"

    if senior_path.exists():
        samples_data["resumes"]["senior_fullstack"] = senior_path.read_text(encoding="utf-8")
    if stuffed_path.exists():
        samples_data["resumes"]["keyword_stuffed"] = stuffed_path.read_text(encoding="utf-8")
    if junior_path.exists():
        samples_data["resumes"]["junior_dev"] = junior_path.read_text(encoding="utf-8")

    if jobs_path.exists():
        try:
            samples_data["jobs"] = json.loads(jobs_path.read_text(encoding="utf-8"))
        except Exception:
            samples_data["jobs"] = []

    return samples_data

@app.post(f"{settings.API_V1_PREFIX}/analyze", response_model=FullAnalysisResponse)
async def analyze_application(
    file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    job_description: str = Form(...),
    target_role: Optional[str] = Form(None)
):
    """
    Primary analysis endpoint.
    Accepts either an uploaded resume file (PDF, DOCX, TXT) or raw pasted resume text.
    """
    raw_text = ""
    file_metadata = {}

    if file and file.filename:
        # Check file extension
        ext = Path(file.filename).suffix.lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file format '{ext}'. Allowed formats: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )

        content = await file.read()
        if len(content) > settings.MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds maximum permitted limit of 15MB."
            )

        parsed_resume = parser_service.parse_file(content, file.filename)
        # Reconstruct text for semantic analysis
        raw_text = "\n".join([
            parsed_resume.sections.summary or "",
            " ".join(parsed_resume.sections.experience),
            " ".join(parsed_resume.sections.education),
            " ".join(parsed_resume.sections.skills),
            " ".join(parsed_resume.sections.projects),
            " ".join(parsed_resume.sections.certifications)
        ]).strip()
        if not raw_text or len(raw_text) < 30:
            # Fallback to plain decoding
            raw_text = parser_service._extract_plain_text(content)

        file_metadata = {
            "filename": file.filename,
            "content_type": file.content_type,
            "size_bytes": len(content),
            "estimated_pages": parsed_resume.estimated_page_count
        }

    elif resume_text and resume_text.strip():
        raw_text = resume_text.strip()
        parsed_resume = parser_service.parse_text(raw_text)
        file_metadata = {
            "filename": "pasted_text_input.txt",
            "content_type": "text/plain",
            "size_bytes": len(raw_text.encode("utf-8")),
            "estimated_pages": parsed_resume.estimated_page_count
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either an uploaded resume file or resume_text must be provided."
        )

    if not job_description or len(job_description.strip()) < 15:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description must be provided with at least 15 characters for meaningful matching."
        )

    # 1. ATS Scoring and Skills Gap Analysis
    ats_breakdown, skills_analysis = ats_scorer.analyze(parsed_resume, raw_text, job_description)

    # 2. Application Anomaly & Fraud Detection
    anomalies = anomaly_detector.detect_anomalies(parsed_resume, raw_text)

    # 3. AI Bullet Point Optimization
    optimizations = ai_optimizer.optimize_bullets(parsed_resume.all_bullet_points)

    # 4. Tailored Interview Question Generation
    interview_prep = ai_optimizer.generate_interview_questions(parsed_resume, skills_analysis, job_description)

    return FullAnalysisResponse(
        success=True,
        metadata={
            "analysis_timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "file": file_metadata,
            "target_role": target_role or "Specified Job Specification"
        },
        contact=parsed_resume.contact,
        parsed_summary={
            "word_count": parsed_resume.word_count,
            "char_count": parsed_resume.char_count,
            "estimated_pages": parsed_resume.estimated_page_count,
            "total_bullets_identified": len(parsed_resume.all_bullet_points),
            "total_skills_extracted": len(parsed_resume.extracted_skills),
            "sections_found": [
                s for s, val in parsed_resume.sections.model_dump().items()
                if val
            ]
        },
        ats_scores=ats_breakdown,
        skills_analysis=skills_analysis,
        anomalies=anomalies,
        bullet_optimizations=optimizations,
        interview_prep=interview_prep
    )

@app.post(f"{settings.API_V1_PREFIX}/analyze-text", response_model=FullAnalysisResponse)
async def analyze_application_json(payload: TextAnalysisRequest):
    """JSON API wrapper for automated headless or programmatic analysis."""
    parsed_resume = parser_service.parse_text(payload.resume_text)
    ats_breakdown, skills_analysis = ats_scorer.analyze(parsed_resume, payload.resume_text, payload.job_description)
    anomalies = anomaly_detector.detect_anomalies(parsed_resume, payload.resume_text)
    optimizations = ai_optimizer.optimize_bullets(parsed_resume.all_bullet_points)
    interview_prep = ai_optimizer.generate_interview_questions(parsed_resume, skills_analysis, payload.job_description)

    return FullAnalysisResponse(
        success=True,
        metadata={
            "analysis_timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "target_role": payload.target_role or "General Evaluation"
        },
        contact=parsed_resume.contact,
        parsed_summary={
            "word_count": parsed_resume.word_count,
            "char_count": parsed_resume.char_count,
            "estimated_pages": parsed_resume.estimated_page_count,
            "total_bullets_identified": len(parsed_resume.all_bullet_points),
            "total_skills_extracted": len(parsed_resume.extracted_skills),
        },
        ats_scores=ats_breakdown,
        skills_analysis=skills_analysis,
        anomalies=anomalies,
        bullet_optimizations=optimizations,
        interview_prep=interview_prep
    )

# --- SYSTEM DESIGN & DISTRIBUTED ARCHITECTURE ENDPOINTS ---

@app.get(f"{settings.API_V1_PREFIX}/system-design/architecture")
async def get_system_architecture():
    """Return complete distributed system topology and technical whitepaper."""
    return system_simulator.get_architecture_overview()

@app.post(f"{settings.API_V1_PREFIX}/system-design/simulate", response_model=SimulationResponse)
async def simulate_system_load(request: SimulationRequest):
    """
    Simulate distributed resume processing pipeline under custom QPS load,
    worker pools, and caching conditions.
    """
    return system_simulator.simulate_pipeline_run(request)
