"""
Pydantic data schemas for CV / Resume Parsing, ATS Scoring, Anomaly Detection, and Optimization.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

class ContactInfo(BaseModel):
    name: Optional[str] = "Candidate"
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None

class ParsedSections(BaseModel):
    summary: Optional[str] = None
    experience: List[str] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)

class ParsedResume(BaseModel):
    contact: ContactInfo
    word_count: int
    char_count: int
    estimated_page_count: int
    sections: ParsedSections
    all_bullet_points: List[str] = Field(default_factory=list)
    extracted_skills: List[str] = Field(default_factory=list)

class SkillAnalysisResult(BaseModel):
    matched_skills: List[str] = Field(default_factory=list)
    missing_required: List[str] = Field(default_factory=list)
    missing_preferred: List[str] = Field(default_factory=list)
    skill_match_percentage: float = 0.0
    detected_candidate_skills_by_category: Dict[str, List[str]] = Field(default_factory=dict)
    target_job_skills_by_category: Dict[str, List[str]] = Field(default_factory=dict)

class AnomalyItem(BaseModel):
    id: str
    severity: str  # "CRITICAL", "MODERATE", "LOW", "INFO"
    category: str  # "KEYWORD_STUFFING", "FORMATTING", "AI_BOILERPLATE", "METRIC_DEFICIT", "TIMELINE"
    title: str
    description: str
    evidence: Optional[str] = None
    remediation: str

class AtsCategoryScore(BaseModel):
    score: float
    max_score: float = 100.0
    weight: float
    feedback: str

class AtsScoreBreakdown(BaseModel):
    overall_score: int
    letter_grade: str  # "A+", "A", "B", "C", "D"
    category_scores: Dict[str, AtsCategoryScore]
    summary_assessment: str
    strengths: List[str] = Field(default_factory=list)
    critical_improvements: List[str] = Field(default_factory=list)

class BulletOptimization(BaseModel):
    original: str
    optimized: str
    framework: str = "Google X-Y-Z Formula"
    rationale: str

class InterviewPrepItem(BaseModel):
    category: str  # "System Design", "Technical Deep Dive", "Behavioral / Leadership", "Skill Gap Defense"
    question: str
    rationale: str
    suggested_response_strategy: str

class TextAnalysisRequest(BaseModel):
    resume_text: str
    job_description: str
    target_role: Optional[str] = None

class FullAnalysisResponse(BaseModel):
    success: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)
    contact: ContactInfo
    parsed_summary: Dict[str, Any]
    ats_scores: AtsScoreBreakdown
    skills_analysis: SkillAnalysisResult
    anomalies: List[AnomalyItem]
    bullet_optimizations: List[BulletOptimization]
    interview_prep: List[InterviewPrepItem]
