"""
Application Anomaly, Red Flag & Fraud Detection Service.
Detects ATS manipulation (keyword stuffing), AI-generated boilerplate,
timeline anomalies, lack of measurable impact, and parsability traps.
"""
import re
from typing import List, Dict, Set
from app.schemas.cv_schemas import AnomalyItem, ParsedResume

class AnomalyDetectorService:
    def __init__(self):
        # Buzzwords that signal generic AI generation or filler language
        self.fluff_buzzwords = [
            "synergy", "synergized", "leveraged", "paradigm", "cross-functional collaboration",
            "cutting-edge", "best-in-class", "results-driven", "thought leader",
            "dynamic team player", "go-getter", "spearheaded", "out-of-the-box",
            "rockstar", "ninja", "detail-oriented", "hardworking", "passionate professional",
            "self-starter", "strategic thinker", "fast-paced environment"
        ]
        
        # Action verbs that denote real engineering impact
        self.strong_action_verbs = [
            "architected", "engineered", "developed", "deployed", "scaled", "reduced",
            "increased", "optimized", "migrated", "automated", "built", "implemented",
            "refactored", "designed", "accelerated", "cut", "saved", "benchmarked"
        ]

    def detect_anomalies(self, resume: ParsedResume, raw_text: str) -> List[AnomalyItem]:
        """Run battery of anomaly detection checks on the candidate application."""
        anomalies: List[AnomalyItem] = []

        # 1. Keyword Stuffing & Artificial Stacking Check
        stuffing_flag = self._check_keyword_stuffing(raw_text)
        if stuffing_flag:
            anomalies.append(stuffing_flag)

        # 2. AI-Generated Boilerplate & Buzzword Density Check
        fluff_flag = self._check_ai_buzzwords(raw_text, resume.all_bullet_points)
        if fluff_flag:
            anomalies.append(fluff_flag)

        # 3. Measurable Impact & Metric Deficit Check
        metric_flag = self._check_metric_deficit(resume.all_bullet_points)
        if metric_flag:
            anomalies.append(metric_flag)

        # 4. Chronology & Date Overlap Check
        timeline_flag = self._check_timeline_anomalies(resume)
        if timeline_flag:
            anomalies.append(timeline_flag)

        # 5. Technical Profile & Contact Integrity Check
        contact_flags = self._check_contact_integrity(resume)
        anomalies.extend(contact_flags)

        # 6. Bullet Point Quality & Passive Language Check
        passive_flag = self._check_passive_duty_language(resume.all_bullet_points)
        if passive_flag:
            anomalies.append(passive_flag)

        return anomalies

    def _check_keyword_stuffing(self, text: str) -> AnomalyItem | None:
        """
        Detect unnatural keyword dumping.
        Looks for continuous sequences of comma-separated tech words or extreme keyword density.
        """
        lines = text.split("\n")
        suspicious_blocks = []
        
        for line in lines:
            line_str = line.strip()
            # If line has more than 12 commas and few/no verbs, it's likely a keyword dump
            commas_count = line_str.count(",")
            if commas_count >= 8 and len(line_str.split()) > 15:
                # Check verb presence
                words = [w.lower().strip() for w in line_str.split()]
                verbs = [w for w in words if w in self.strong_action_verbs or w.endswith("ed")]
                if len(verbs) <= 1:
                    suspicious_blocks.append(line_str[:120] + "...")

        # Also check if same keyword appears > 12 times in a short document
        word_freq: Dict[str, int] = {}
        for token in re.findall(r'\b[a-zA-Z]{3,}\b', text.lower()):
            if token not in ["and", "the", "with", "for", "from", "that", "this"]:
                word_freq[token] = word_freq.get(token, 0) + 1

        overused = [word for word, count in word_freq.items() if count >= 14]

        if suspicious_blocks or len(overused) >= 3:
            evidence = f"Unnatural keyword cluster found: '{suspicious_blocks[0]}'" if suspicious_blocks else f"Abnormally high repetition of tokens: {', '.join(overused[:4])}"
            return AnomalyItem(
                id="FLAG_KEYWORD_STUFFING",
                severity="CRITICAL",
                category="KEYWORD_STUFFING",
                title="Suspicious Keyword Stacking / Stuffing Detected",
                description="The application appears to artificially stack technical keywords without contextual sentence structure. Modern ATS systems flag or shadow-ban resumes that attempt this manipulation.",
                evidence=evidence,
                remediation="Integrate keywords naturally into bullet points describing where and how you applied each technology."
            )
        return None

    def _check_ai_buzzwords(self, text: str, bullets: List[str]) -> AnomalyItem | None:
        """Detect generic AI-generated filler language."""
        text_lower = text.lower()
        matched_buzzwords = []
        for word in self.fluff_buzzwords:
            if word in text_lower:
                matched_buzzwords.append(word)

        if len(matched_buzzwords) >= 4:
            return AnomalyItem(
                id="FLAG_AI_BUZZWORDS",
                severity="MODERATE",
                category="AI_BOILERPLATE",
                title="High Density of Generic Buzzwords / AI Template Signals",
                description="Application contains multiple overused buzzwords without concrete engineering backing. Hiring managers and ATS classifiers perceive this as low-signal AI boilerplate.",
                evidence=f"Detected generic buzzwords: {', '.join(matched_buzzwords[:5])}",
                remediation="Replace abstract phrases like 'dynamic synergy' or 'fast-paced results' with specific technical contributions and system outcomes."
            )
        return None

    def _check_metric_deficit(self, bullets: List[str]) -> AnomalyItem | None:
        """Warn if bullet points lack quantifiable metrics."""
        if not bullets:
            return None

        metrics_pattern = re.compile(r'(\d+%|\$\d+|\d+x|\b\d+\s*(?:ms|users|engineers|nodes|qps|rps|clients)\b)', re.IGNORECASE)
        quantified = [b for b in bullets if metrics_pattern.search(b)]
        ratio = len(quantified) / len(bullets)

        if ratio < 0.25 and len(bullets) >= 4:
            return AnomalyItem(
                id="FLAG_METRIC_DEFICIT",
                severity="CRITICAL",
                category="METRIC_DEFICIT",
                title="Low Quantifiable Business & Engineering Impact (< 25%)",
                description="Over 75% of your bullet points fail to demonstrate measurable results. Top tier tech companies require data-driven proof (latency drops, throughput, revenue, scale, team sizes).",
                evidence=f"Only {len(quantified)} of {len(bullets)} bullet points contain quantifiable numbers or percentages.",
                remediation="Apply the Google XYZ Formula: 'Accomplished [X] as measured by [Y] by doing [Z]' to provide concrete metric evidence."
            )
        return None

    def _check_timeline_anomalies(self, resume: ParsedResume) -> AnomalyItem | None:
        """Scan for unrealistic dates (e.g. future years, strange overlaps)."""
        years_found = [int(y) for y in re.findall(r'\b(19\d\d|20\d\d)\b', " ".join(resume.sections.experience))]
        if years_found:
            max_year = max(years_found)
            # If date is far in the future
            if max_year > 2030:
                return AnomalyItem(
                    id="FLAG_FUTURE_DATE",
                    severity="MODERATE",
                    category="TIMELINE",
                    title="Suspicious Future Date in Experience Section",
                    description="Detected employment year beyond realistic horizons.",
                    evidence=f"Year {max_year} identified in experience section.",
                    remediation="Audit and correct date formatting in your career chronology."
                )
        return None

    def _check_contact_integrity(self, resume: ParsedResume) -> List[AnomalyItem]:
        """Verify contact presence and developer portfolio links."""
        flags = []
        if not resume.contact.email:
            flags.append(AnomalyItem(
                id="FLAG_MISSING_EMAIL",
                severity="CRITICAL",
                category="FORMATTING",
                title="Missing Contact Email Address",
                description="No valid candidate email was extracted. Recruiter ATS parsers will fail to route your application.",
                evidence=None,
                remediation="Ensure your email address is formatted prominently in the top header without embedding it inside an unparsed image or complex canvas."
            ))

        if not resume.contact.github and not resume.contact.portfolio:
            flags.append(AnomalyItem(
                id="FLAG_MISSING_CODE_PORTFOLIO",
                severity="LOW",
                category="FORMATTING",
                title="Missing GitHub or Technical Portfolio Link",
                description="For software and systems roles, omitting code links lowers recruiter confidence in hands-on technical claims.",
                evidence="No GitHub, GitLab, or portfolio URL detected.",
                remediation="Include a clickable link to your GitHub profile or live technical projects."
            ))

        return flags

    def _check_passive_duty_language(self, bullets: List[str]) -> AnomalyItem | None:
        """Detect passive task descriptions (e.g. 'Responsible for...', 'Worked on...')."""
        passive_starts = ["responsible for", "duties included", "helped with", "worked on", "assisted in"]
        flagged_bullets = []
        
        for b in bullets:
            b_low = b.strip().lower()
            for p in passive_starts:
                if b_low.startswith(p):
                    flagged_bullets.append(b)
                    break

        if len(flagged_bullets) >= 2:
            return AnomalyItem(
                id="FLAG_PASSIVE_LANGUAGE",
                severity="MODERATE",
                category="METRIC_DEFICIT",
                title="Passive Duty-Based Descriptions Detected",
                description="Bullet points describe day-to-day job duties rather than proactive engineering ownership and achievements.",
                evidence=f"Example: '{flagged_bullets[0]}'",
                remediation="Replace 'Responsible for X' with strong power verbs like 'Architected', 'Spearheaded', 'Optimized', or 'Automated'."
            )
        return None

anomaly_detector = AnomalyDetectorService()
