"""
Multi-format Resume Parsing & Section Segmentation Service.
Supports PDF (via pypdf), DOCX (via python-docx), and plain text files.
"""
import io
import re
from typing import Dict, List, Optional, Tuple
import pypdf
import docx

from app.schemas.cv_schemas import ContactInfo, ParsedResume, ParsedSections
from app.services.skills_taxonomy import get_flat_skill_set

class ResumeParserService:
    def __init__(self):
        # Common section heading patterns
        self.section_patterns = {
            "summary": re.compile(r"^(professional\s+summary|summary|profile|about\s+me|objective)", re.IGNORECASE),
            "experience": re.compile(r"^(work\s+experience|experience|employment\s+history|professional\s+experience|career\s+history)", re.IGNORECASE),
            "education": re.compile(r"^(education|academic\s+background|academics|qualifications)", re.IGNORECASE),
            "skills": re.compile(r"^(technical\s+skills|skills|technologies|core\s+competencies|skillset)", re.IGNORECASE),
            "projects": re.compile(r"^(projects|key\s+projects|personal\s+projects|technical\s+projects)", re.IGNORECASE),
            "certifications": re.compile(r"^(certifications|licenses|courses|accreditations)", re.IGNORECASE)
        }

    def parse_file(self, file_bytes: bytes, filename: str) -> ParsedResume:
        """Parse raw file bytes based on file extension."""
        ext = filename.lower().split(".")[-1]
        
        if ext == "pdf":
            text, page_count = self._extract_pdf_text(file_bytes)
        elif ext in ["docx", "doc"]:
            text, page_count = self._extract_docx_text(file_bytes)
        else:
            text = self._extract_plain_text(file_bytes)
            page_count = max(1, len(text.split()) // 450)

        return self.parse_text(text, estimated_page_count=page_count)

    def _extract_pdf_text(self, file_bytes: bytes) -> Tuple[str, int]:
        """Extract text from PDF using pypdf."""
        try:
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            pages_text = []
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    pages_text.append(t)
            full_text = "\n".join(pages_text)
            return full_text, len(reader.pages)
        except Exception as e:
            # Fallback
            plain = self._extract_plain_text(file_bytes)
            return plain, 1

    def _extract_docx_text(self, file_bytes: bytes) -> Tuple[str, int]:
        """Extract text from DOCX using python-docx."""
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        paragraphs.append(row_text)
            full_text = "\n".join(paragraphs)
            word_count = len(full_text.split())
            return full_text, max(1, word_count // 450)
        except Exception:
            plain = self._extract_plain_text(file_bytes)
            return plain, 1

    def _extract_plain_text(self, file_bytes: bytes) -> str:
        """Attempt UTF-8 decoding with fallback to Latin-1."""
        try:
            return file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            return file_bytes.decode("latin-1", errors="ignore")

    def parse_text(self, raw_text: str, estimated_page_count: Optional[int] = None) -> ParsedResume:
        """Parse raw text string into structured ParsedResume model."""
        clean_text = raw_text.replace("\r\n", "\n").replace("\r", "\n").strip()
        words = clean_text.split()
        word_count = len(words)
        char_count = len(clean_text)
        
        if not estimated_page_count or estimated_page_count < 1:
            estimated_page_count = max(1, round(word_count / 450))

        contact = self._extract_contact_info(clean_text)
        sections = self._extract_sections(clean_text)
        bullet_points = self._extract_bullet_points(clean_text)
        extracted_skills = list(get_flat_skill_set(clean_text))

        return ParsedResume(
            contact=contact,
            word_count=word_count,
            char_count=char_count,
            estimated_page_count=estimated_page_count,
            sections=sections,
            all_bullet_points=bullet_points,
            extracted_skills=extracted_skills
        )

    def _extract_contact_info(self, text: str) -> ContactInfo:
        """Extract candidate email, phone, links, and name."""
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        
        # Email Regex
        email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
        email_match = re.search(email_pattern, text)
        email = email_match.group(0) if email_match else None

        # Phone Regex (Handles +1, +91, parens, hyphens)
        phone_pattern = r'(?:(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4})'
        phone_matches = re.findall(phone_pattern, text)
        phone = None
        for p in phone_matches:
            cleaned_digits = re.sub(r'\D', '', p)
            if 9 <= len(cleaned_digits) <= 15:
                phone = p.strip()
                break

        # LinkedIn Regex
        linkedin_pattern = r'(https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+)'
        linkedin_match = re.search(linkedin_pattern, text)
        linkedin = linkedin_match.group(0) if linkedin_match else None

        # GitHub Regex
        github_pattern = r'(https?://(?:www\.)?github\.com/[a-zA-Z0-9_-]+)'
        github_match = re.search(github_pattern, text)
        github = github_match.group(0) if github_match else None

        # Portfolio Regex
        portfolio = None
        url_pattern = r'https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?'
        all_urls = re.findall(url_pattern, text)
        for url in all_urls:
            if "linkedin.com" not in url and "github.com" not in url:
                portfolio = url
                break

        # Name Heuristic: Candidate name is typically on line 1 or 2
        name = "Candidate"
        if lines:
            first_line = lines[0]
            # If line is short and doesn't look like an email or heading
            if len(first_line.split()) <= 4 and not re.search(r'[@\/\:\\]', first_line):
                name = first_line.title()
            elif len(lines) > 1 and len(lines[1].split()) <= 4 and not re.search(r'[@\/\:\\]', lines[1]):
                name = lines[1].title()

        return ContactInfo(
            name=name,
            email=email,
            phone=phone,
            linkedin=linkedin,
            github=github,
            portfolio=portfolio
        )

    def _extract_sections(self, text: str) -> ParsedSections:
        """Segment raw resume text into distinct functional sections."""
        lines = text.split("\n")
        current_section = None
        sections_dict: Dict[str, List[str]] = {
            "summary": [],
            "experience": [],
            "education": [],
            "skills": [],
            "projects": [],
            "certifications": []
        }

        for line in lines:
            clean_line = line.strip()
            if not clean_line:
                continue

            matched_section = None
            # Check if this line is a section heading
            if len(clean_line) < 45 and not clean_line.endswith("."):
                for section_name, pattern in self.section_patterns.items():
                    if pattern.search(clean_line):
                        matched_section = section_name
                        break

            if matched_section:
                current_section = matched_section
            elif current_section:
                sections_dict[current_section].append(clean_line)

        summary_text = " ".join(sections_dict["summary"]) if sections_dict["summary"] else None
        
        return ParsedSections(
            summary=summary_text,
            experience=sections_dict["experience"],
            education=sections_dict["education"],
            skills=sections_dict["skills"],
            projects=sections_dict["projects"],
            certifications=sections_dict["certifications"]
        )

    def _extract_bullet_points(self, text: str) -> List[str]:
        """Extract individual achievement statements and bullet points."""
        bullet_symbols = r'^[\s]*[•\-\*\⁃\▪\–\—\>]\s*'
        numbered_pattern = r'^[\s]*\d+[\.\)]\s*'
        
        lines = text.split("\n")
        bullets = []
        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
            if re.match(bullet_symbols, line) or re.match(numbered_pattern, line):
                clean_bullet = re.sub(bullet_symbols, '', line_str)
                clean_bullet = re.sub(numbered_pattern, '', clean_bullet).strip()
                if len(clean_bullet.split()) >= 3:
                    bullets.append(clean_bullet)
            elif len(line_str) > 30 and line_str[0].isupper() and (line_str.endswith(".") or len(line_str.split()) > 7):
                # Might be an unbulleted sentence in experience
                bullets.append(line_str)

        return bullets

parser_service = ResumeParserService()
