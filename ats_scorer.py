"""
Multi-Dimensional ATS Scoring & Skills Analysis Engine.
Calculates realistic recruitment scores matching enterprise ATS algorithms (Workday/Lever/Taleo).
"""
import re
from typing import Dict, List, Set, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.schemas.cv_schemas import (
    AtsCategoryScore,
    AtsScoreBreakdown,
    ContactInfo,
    ParsedResume,
    SkillAnalysisResult,
)
from app.services.skills_taxonomy import (
    extract_skills_from_text,
    get_flat_skill_set,
    normalize_skill_name,
)

class AtsScorerService:
    def __init__(self):
        self.metrics_regex = re.compile(
            r'(\b\d+(?:\.\d+)?%|\$\d+(?:,\d+)*(?:\.\d+)?[kmb]?|\b\d+x\b|\b\d+\s*(?:ms|seconds|minutes|hours|days|weeks|months|years|users|qps|rps|tps|clients|teams|engineers|nodes|servers|requests)\b)',
            re.IGNORECASE
        )

    def analyze(self, resume: ParsedResume, raw_resume_text: str, job_description: str) -> Tuple[AtsScoreBreakdown, SkillAnalysisResult]:
        """Execute full ATS scoring and skills gap analysis."""
        
        # 1. Skills Gap Analysis
        skills_result = self._analyze_skills(resume, raw_resume_text, job_description)
        
        # 2. Semantic Relevance (TF-IDF Cosine Similarity)
        semantic_score = self._compute_semantic_score(raw_resume_text, job_description)
        
        # 3. Technical Skills Score
        skills_score = skills_result.skill_match_percentage
        
        # 4. Quantifiable Impact & Metrics Score
        impact_score, impact_feedback = self._compute_impact_metrics_score(resume.all_bullet_points)
        
        # 5. Experience & Title Alignment Score
        exp_score, exp_feedback = self._compute_experience_alignment(resume, job_description)
        
        # 6. ATS Format & Parsability Score
        format_score, format_feedback = self._compute_format_score(resume)

        # Category Weights
        # Skills: 35%, Semantic: 25%, Impact: 15%, Experience: 15%, Format: 10%
        overall = (
            (skills_score * 0.35) +
            (semantic_score * 0.25) +
            (impact_score * 0.15) +
            (exp_score * 0.15) +
            (format_score * 0.10)
        )
        final_score = int(round(max(5, min(99, overall))))

        # Determine Letter Grade
        if final_score >= 90:
            letter_grade = "A+"
            assessment = "Exceptional ATS match. Top tier candidate alignment with job requirements."
        elif final_score >= 80:
            letter_grade = "A"
            assessment = "Strong ATS match. Well qualified with minor keyword or metric optimizations needed."
        elif final_score >= 70:
            letter_grade = "B"
            assessment = "Moderate fit. Passes basic filters but lacks several critical keywords or metrics."
        elif final_score >= 55:
            letter_grade = "C"
            assessment = "Below average alignment. Significant risk of algorithmic screening rejection."
        else:
            letter_grade = "D"
            assessment = "Critical ATS mismatch. Missing essential skills, structure, or core domain requirements."

        # Compile Strengths & Actionable Improvements
        strengths = []
        improvements = []

        if skills_score >= 75:
            strengths.append(f"High technical skill alignment ({len(skills_result.matched_skills)} key technologies matched).")
        else:
            improvements.append(f"Add missing required technologies: {', '.join(skills_result.missing_required[:5])}.")

        if impact_score >= 70:
            strengths.append("Strong usage of quantifiable metrics and business impact in bullet points.")
        else:
            improvements.append("Quantify achievements: Use specific metrics (%, $, latency, scale, team sizes).")

        if semantic_score >= 65:
            strengths.append("High contextual and thematic relevance to the role description.")
        else:
            improvements.append("Incorporate more industry-standard terminology from the job description.")

        if format_score >= 85:
            strengths.append("Clean ATS-friendly document structure with standard section boundaries.")
        else:
            improvements.append(format_feedback)

        category_scores = {
            "skills_coverage": AtsCategoryScore(
                score=round(skills_score, 1),
                weight=0.35,
                feedback=f"{len(skills_result.matched_skills)} matched / {len(skills_result.missing_required)} missing required skills."
            ),
            "semantic_relevance": AtsCategoryScore(
                score=round(semantic_score, 1),
                weight=0.25,
                feedback="Contextual terminology overlap between CV and job description."
            ),
            "quantifiable_impact": AtsCategoryScore(
                score=round(impact_score, 1),
                weight=0.15,
                feedback=impact_feedback
            ),
            "experience_alignment": AtsCategoryScore(
                score=round(exp_score, 1),
                weight=0.15,
                feedback=exp_feedback
            ),
            "ats_format_readability": AtsCategoryScore(
                score=round(format_score, 1),
                weight=0.10,
                feedback=format_feedback
            ),
        }

        breakdown = AtsScoreBreakdown(
            overall_score=final_score,
            letter_grade=letter_grade,
            category_scores=category_scores,
            summary_assessment=assessment,
            strengths=strengths,
            critical_improvements=improvements
        )

        return breakdown, skills_result

    def _analyze_skills(self, resume: ParsedResume, resume_text: str, job_description: str) -> SkillAnalysisResult:
        """Extract and cross-match skills between candidate and job posting."""
        candidate_skills = get_flat_skill_set(resume_text)
        candidate_categorized = extract_skills_from_text(resume_text)
        # Convert set to sorted list for serialization
        candidate_cat_dict = {cat: sorted(list(skills)) for cat, skills in candidate_categorized.items()}

        job_skills = get_flat_skill_set(job_description)
        job_categorized = extract_skills_from_text(job_description)
        job_cat_dict = {cat: sorted(list(skills)) for cat, skills in job_categorized.items()}

        if not job_skills:
            # Fallback if job description has minimal tech keywords
            return SkillAnalysisResult(
                matched_skills=sorted(list(candidate_skills)),
                missing_required=[],
                missing_preferred=[],
                skill_match_percentage=80.0,
                detected_candidate_skills_by_category=candidate_cat_dict,
                target_job_skills_by_category=job_cat_dict
            )

        matched = sorted(list(candidate_skills.intersection(job_skills)))
        missing = sorted(list(job_skills.difference(candidate_skills)))

        # Heuristic: split missing into required (repeated or high priority) vs preferred
        job_lower = job_description.lower()
        missing_required = []
        missing_preferred = []

        for skill in missing:
            occurrences = len(re.findall(r'\b' + re.escape(skill.lower()) + r'\b', job_lower))
            if occurrences >= 2 or "require" in job_lower or "must" in job_lower:
                missing_required.append(skill)
            else:
                missing_preferred.append(skill)

        # If missing_required is empty but missing exists, put top half in required
        if not missing_required and missing:
            half = max(1, len(missing) // 2)
            missing_required = missing[:half]
            missing_preferred = missing[half:]

        # Calculate percentage
        total_job_skills = len(job_skills)
        match_pct = (len(matched) / total_job_skills) * 100.0 if total_job_skills > 0 else 75.0
        match_pct = min(100.0, max(10.0, match_pct))

        return SkillAnalysisResult(
            matched_skills=matched,
            missing_required=missing_required,
            missing_preferred=missing_preferred,
            skill_match_percentage=round(match_pct, 1),
            detected_candidate_skills_by_category=candidate_cat_dict,
            target_job_skills_by_category=job_cat_dict
        )

    def _compute_semantic_score(self, resume_text: str, job_description: str) -> float:
        """Calculate TF-IDF Cosine Similarity between documents."""
        try:
            vectorizer = TfidfVectorizer(
                stop_words='english',
                ngram_range=(1, 2),
                max_features=2500
            )
            tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])
            sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            # Normal ATS similarity rarely exceeds 0.55; scale appropriately
            normalized = 25.0 + (sim * 150.0)
            return round(min(98.0, max(30.0, normalized)), 1)
        except Exception:
            return 70.0

    def _compute_impact_metrics_score(self, bullets: List[str]) -> Tuple[float, str]:
        """Measure what percentage of bullet points include concrete metrics."""
        if not bullets:
            return 30.0, "No bullet points or achievement statements detected."

        quantified_count = 0
        for b in bullets:
            if self.metrics_regex.search(b):
                quantified_count += 1

        ratio = (quantified_count / len(bullets))
        score = min(100.0, ratio * 150.0)  # 66% metrics yields ~100
        score = max(20.0, score)

        pct = int(ratio * 100)
        feedback = f"{quantified_count} of {len(bullets)} bullets ({pct}%) contain quantifiable metrics (%, $, latency, scale)."
        return round(score, 1), feedback

    def _compute_experience_alignment(self, resume: ParsedResume, job_description: str) -> Tuple[float, str]:
        """Check seniority alignment (Junior, Senior, Staff, Lead)."""
        jd_lower = job_description.lower()
        resume_lower = (resume.sections.summary or "") + " " + " ".join(resume.sections.experience)

        seniority_levels = {
            "Lead / Staff / Principal": ["staff", "principal", "architect", "lead", "head of", "director"],
            "Senior": ["senior", "sr.", "sr ", "lead", "advanced"],
            "Mid-Level": ["mid", "intermediate", "experienced"],
            "Junior / Entry": ["junior", "entry", "intern", "associate", "graduate"]
        }

        target_level = "Mid-Level"
        for level, keywords in seniority_levels.items():
            if any(k in jd_lower for k in keywords):
                target_level = level
                break

        # Check candidate's title keywords
        candidate_level = "Mid-Level"
        for level, keywords in seniority_levels.items():
            if any(k in resume_lower.lower() for k in keywords):
                candidate_level = level
                break

        # Match check
        if target_level == candidate_level or (target_level == "Senior" and candidate_level == "Lead / Staff / Principal"):
            return 95.0, f"Candidate matches target seniority level ({candidate_level})."
        elif "Senior" in target_level and ("Junior" in candidate_level):
            return 45.0, f"Role requires Senior experience; resume indicates Junior/Associate level."
        elif "Lead" in target_level and ("Junior" in candidate_level or "Mid" in candidate_level):
            return 50.0, f"Role requires Leadership/Architect skills; resume leans operational."
        else:
            return 80.0, f"Seniority compatible (Target: {target_level}, Candidate: {candidate_level})."

    def _compute_format_score(self, resume: ParsedResume) -> Tuple[float, str]:
        """Evaluate ATS structural compatibility and length."""
        score = 100.0
        penalties = []

        # Word count checks
        if resume.word_count < 120:
            score -= 30.0
            penalties.append("Resume is unusually brief (< 120 words).")
        elif resume.word_count < 180:
            score -= 10.0
            penalties.append("Resume is somewhat concise (< 180 words).")
        elif resume.word_count > 1500:
            score -= 15.0
            penalties.append("Resume exceeds ideal ATS length (> 1,500 words).")

        # Contact info checks
        if not resume.contact.email:
            score -= 20.0
            penalties.append("Missing contact email address.")
        if not resume.contact.phone:
            score -= 10.0
            penalties.append("Missing telephone contact.")

        # Section presence checks
        if not resume.sections.experience and len(resume.all_bullet_points) < 3:
            score -= 20.0
            penalties.append("Experience section headers not clearly recognized.")

        if not resume.sections.education:
            score -= 10.0
            penalties.append("Education section missing or non-standard heading.")

        score = max(20.0, min(100.0, score))
        feedback = " ".join(penalties) if penalties else "All standard ATS sections and contact data correctly identified."
        return round(score, 1), feedback

ats_scorer = AtsScorerService()
