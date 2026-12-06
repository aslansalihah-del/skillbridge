"""
resume_parser.py
-----------------
Reads a resume PDF and pulls out:
  * skills  (by searching the text for every skill/alias in skills_data.SKILLS)
  * name, email, phone
  * sections (summary, education, experience, projects, certifications)
"""
import io
import re

from pypdf import PdfReader

from skills_data import SKILLS, CASE_SENSITIVE_SKILLS


def extract_text(file_bytes, filename=""):
    """Get plain text out of a PDF (or a .txt file)."""
    if filename.lower().endswith(".txt"):
        return file_bytes.decode("utf-8", errors="ignore")
    reader = PdfReader(io.BytesIO(file_bytes))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _alias_pattern(alias):
    # Match the alias as a whole word: "java" must not match inside "javascript"
    return re.compile(r"(?<![A-Za-z0-9+#])" + re.escape(alias) + r"(?![A-Za-z0-9+#])", re.IGNORECASE)


_PATTERNS = {name: [_alias_pattern(a) for a in aliases] for name, aliases in SKILLS.items()}


def find_skills(text):
    """Return a sorted list of skills mentioned in the text."""
    found = set()
    for name, patterns in _PATTERNS.items():
        if any(p.search(text) for p in patterns):
            found.add(name)
    # "C" and "R" only count as a capital letter on their own (not "C++", "R&D")
    for name, letter in CASE_SENSITIVE_SKILLS.items():
        if re.search(r"(?<![A-Za-z0-9])" + letter + r"(?![A-Za-z0-9+#&.])", text):
            found.add(name)
    return sorted(found)


SECTION_HEADINGS = {
    "summary": ["summary", "professional summary", "profile", "objective", "career objective", "about me"],
    "education": ["education", "academic details", "academics", "qualifications", "educational qualification"],
    "experience": ["experience", "work experience", "professional experience", "employment", "internships", "internship"],
    "projects": ["projects", "academic projects", "personal projects"],
    "certifications": ["certifications", "certificates", "courses", "achievements"],
    "skills": ["skills", "technical skills", "key skills", "core competencies"],
}


def split_sections(text):
    """Split resume text into sections using common headings."""
    sections = {k: [] for k in SECTION_HEADINGS}
    current = None
    for line in text.splitlines():
        clean = line.strip().strip(":").strip().lower()
        heading = next((key for key, words in SECTION_HEADINGS.items() if clean in words), None)
        if heading:
            current = heading
            continue
        if current and line.strip():
            sections[current].append(line.strip())
    return {k: "\n".join(v) for k, v in sections.items()}


def parse_resume(file_bytes, filename=""):
    text = extract_text(file_bytes, filename)
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    phone = re.search(r"(\+?\d[\d\s-]{8,14}\d)", text)
    # The name is usually the first short line that is not an email/phone
    name = ""
    for line in lines[:5]:
        if "@" not in line and not re.search(r"\d{5,}", line) and 1 <= len(line.split()) <= 5:
            name = line.title() if line.isupper() else line
            break

    sections = split_sections(text)
    return {
        "text": text,
        "name": name,
        "email": email.group(0) if email else "",
        "phone": phone.group(0).strip() if phone else "",
        "skills": find_skills(text),
        "summary": sections["summary"],
        "education": sections["education"],
        "experience": sections["experience"],
        "projects": sections["projects"],
        "certifications": sections["certifications"],
    }
