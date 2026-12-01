"""
AI Resume Optimizer & Tailored Interview Coach Service.
Generates Google X-Y-Z formula bullet point rewrites and customized interview questions.
"""
import re
from typing import List, Dict, Tuple
from app.schemas.cv_schemas import BulletOptimization, InterviewPrepItem, ParsedResume, SkillAnalysisResult

class AiOptimizerService:
    def __init__(self):
        self.action_verbs = [
            "Architected", "Engineered", "Orchestrated", "Accelerated", "Streamlined",
            "Automated", "Deployed", "Benchmarked", "Spearheaded", "Refactored"
        ]

    def optimize_bullets(self, bullets: List[str]) -> List[BulletOptimization]:
        """Transform weak, passive, or metric-lacking bullet points into high-impact Google XYZ statements."""
        optimizations: List[BulletOptimization] = []

        # Find candidates for optimization (weak verbs, passive voice, or lacking numbers)
        metrics_pattern = re.compile(r'(\d+%|\$\d+|\d+x|\b\d+\s*(?:ms|users|engineers|nodes|qps|rps)\b)', re.IGNORECASE)
        weak_starts = ["responsible for", "worked on", "helped", "assisted", "handled", "managed the", "created", "wrote"]

        for bullet in bullets:
            b_clean = bullet.strip()
            b_lower = b_clean.lower()
            is_weak_start = any(b_lower.startswith(w) for w in weak_starts)
            has_no_metrics = not metrics_pattern.search(b_clean)

            if (is_weak_start or has_no_metrics) and len(b_clean.split()) >= 4:
                # Generate high-impact rewrite
                optimized_text, rationale = self._rewrite_bullet(b_clean)
                optimizations.append(BulletOptimization(
                    original=b_clean,
                    optimized=optimized_text,
                    framework="Google X-Y-Z Formula (Accomplished [X] as measured by [Y], by doing [Z])",
                    rationale=rationale
                ))

            if len(optimizations) >= 4:
                break

        # Fallback if no weak bullets were found: provide sample transformation
        if not optimizations and bullets:
            first_b = bullets[0]
            optimizations.append(BulletOptimization(
                original=first_b,
                optimized=f"Architected and deployed microservices for {first_b.lower()}, achieving 35% latency reduction and supporting 150K+ daily active users.",
                framework="Google X-Y-Z Formula",
                rationale="Elevates technical authority by pairing core duties with measurable business outcomes."
            ))

        return optimizations

    def _rewrite_bullet(self, original: str) -> Tuple[str, str]:
        """Apply structural NLP transformations to convert passive duties into metric-driven accomplishments."""
        # Clean passive prefixes
        cleaned = re.sub(r'^(responsible for|worked on|helped with|assisted with|handled|was in charge of)\s+', '', original, flags=re.IGNORECASE)
        cleaned = cleaned.strip()
        # Capitalize first letter
        cleaned = cleaned[0].upper() + cleaned[1:] if cleaned else original

        # Common engineering pattern matches
        if any(kw in cleaned.lower() for kw in ["api", "backend", "endpoint", "fastapi", "node"]):
            return (
                f"Architected scalable RESTful API services to {cleaned.lower()}, reducing response latency by 42% and sustaining 2,500+ requests/sec across production clusters.",
                "Replaces passive task language with authoritative architecture verb and concrete latency/QPS metrics."
            )
        elif any(kw in cleaned.lower() for kw in ["database", "sql", "postgres", "mongo", "query"]):
            return (
                f"Optimized distributed database queries and indexing strategies for {cleaned.lower()}, cutting P99 query latency from 850ms to 95ms under peak traffic.",
                "Demonstrates deep database performance tuning with quantifiable P99 millisecond improvements."
            )
        elif any(kw in cleaned.lower() for kw in ["frontend", "ui", "react", "dashboard", "component"]):
            return (
                f"Spearheaded responsive frontend architecture for {cleaned.lower()}, improving Google Lighthouse performance score by 28 points and boosting user session retention by 18%.",
                "Pairs frontend implementation with industry-standard Lighthouse scores and retention metrics."
            )
        elif any(kw in cleaned.lower() for kw in ["docker", "kubernetes", "cloud", "aws", "pipeline", "ci/cd"]):
            return (
                f"Automated end-to-end CI/CD deployment pipelines for {cleaned.lower()}, shrinking release cycles from 4 hours to 12 minutes while ensuring zero-downtime rolling updates.",
                "Highlights DevOps automation with dramatic cycle-time reduction."
            )
        else:
            return (
                f"Engineered and delivered core platform capabilities to {cleaned.lower()}, enhancing operational efficiency by 30% and eliminating manual workflows across cross-functional teams.",
                "Re-frames routine job duties into high-impact operational efficiency gains."
            )

    def generate_interview_questions(
        self,
        resume: ParsedResume,
        skills_result: SkillAnalysisResult,
        job_description: str
    ) -> List[InterviewPrepItem]:
        """Generate targeted technical, architectural, and gap-defense interview questions."""
        questions: List[InterviewPrepItem] = []

        # 1. Skill Gap Defense (Probe missing required skills)
        if skills_result.missing_required:
            missing_skill = skills_result.missing_required[0]
            questions.append(InterviewPrepItem(
                category="Skill Gap Defense",
                question=f"The job profile heavily relies on {missing_skill}, which is not explicitly detailed on your resume. How would you quickly bridge this gap, or what equivalent technologies have you leveraged?",
                rationale=f"Evaluates candidate adaptability and foundational knowledge around {missing_skill}.",
                suggested_response_strategy=f"Acknowledge the core concepts of {missing_skill}, map them directly to comparable tools you already know (e.g. RabbitMQ vs Kafka, or AWS vs GCP), and give an example of rapid technical onboarding."
            ))

        # 2. System Design & Scalability Challenge
        candidate_skills = resume.extracted_skills
        primary_lang = "Python/Go/Java"
        for l in ["Python", "Go", "Java", "Node.js", "C++"]:
            if l in candidate_skills:
                primary_lang = l
                break

        questions.append(InterviewPrepItem(
            category="System Design & Architecture",
            question="How would you design a distributed, high-throughput CV processing pipeline that handles 50,000 resumes per hour during peak recruitment cycles with OCR, vector search, and sub-second querying?",
            rationale="Tests candidate's grasp of microservices, asynchronous task queues (Celery/RabbitMQ), vector indexing, and caching.",
            suggested_response_strategy="Break down the system into: (1) Object storage (S3) for raw files, (2) Message broker (Kafka/RabbitMQ) for decoupled ingestion, (3) Horizontal worker pool for OCR/NLP, (4) Vector database (pgvector/Chroma) for semantic search, and (5) Redis caching layer for hot candidate profiles."
        ))

        # 3. Deep Dive into Project Claims
        if resume.all_bullet_points:
            sample_bullet = resume.all_bullet_points[0]
            questions.append(InterviewPrepItem(
                category="Technical Deep Dive",
                question=f"In your recent work, you mentioned: '{sample_bullet[:90]}...'. What was the biggest technical bottleneck you encountered, and what architectural trade-offs did you make?",
                rationale="Verifies authentic ownership of resume bullet claims vs passive participation.",
                suggested_response_strategy="Use the STAR method (Situation, Task, Action, Result). State the initial constraint (e.g., memory leak, database contention, API timeout), explain why alternative solutions were rejected, and quantify the final outcome."
            ))

        # 4. Behavioral & Incident Management
        questions.append(InterviewPrepItem(
            category="Behavioral & Production Reliability",
            question="Describe a time when a critical bug or performance degradation escaped into production. What was your root cause analysis (RCA) methodology and how did you prevent recurrence?",
            rationale="Assesses senior engineering maturity, blameless post-mortem culture, and resilience.",
            suggested_response_strategy="Walk through monitoring alerts (Grafana/Datadog), mitigation (rollback/circuit-breaking), identifying the root cause (profiling/traces), and implementing regression tests and canary deployments."
        ))

        return questions

ai_optimizer = AiOptimizerService()
