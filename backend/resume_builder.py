"""
resume_builder.py
------------------
Creates an ATS-friendly resume PDF.

What makes it ATS-friendly (ATS = Applicant Tracking System, the software companies
use to scan resumes):
  * one single column, read top-to-bottom
  * standard section headings (SUMMARY, SKILLS, EXPERIENCE, PROJECTS, EDUCATION ...)
  * plain standard font (Helvetica), real selectable text
  * no tables, images, icons, columns, headers/footers or graphics
  * simple "-" bullets and the skills written as plain keywords
"""
from fpdf import FPDF

REPLACEMENTS = {"•": "-", "●": "-", "▪": "-", "–": "-", "—": "-", "’": "'", "‘": "'",
                "“": '"', "”": '"', "₹": "Rs.", "…": "...", "\t": " "}


def clean(text):
    """The built-in PDF font only supports basic Latin characters."""
    text = text or ""
    for a, b in REPLACEMENTS.items():
        text = text.replace(a, b)
    return text.encode("latin-1", "ignore").decode("latin-1").strip()


class ResumePDF(FPDF):
    def heading(self, title):
        self.ln(3)
        self.set_font("Helvetica", "B", 11.5)
        self.cell(0, 6, title.upper(), new_x="LMARGIN", new_y="NEXT")
        y = self.get_y()
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.ln(1.5)

    def paragraph(self, text):
        self.set_font("Helvetica", "", 10.5)
        for line in clean(text).splitlines():
            line = line.strip()
            if not line:
                continue
            if line[:1] in "-*":
                line = "- " + line.lstrip("-* ").strip()
            self.multi_cell(0, 5.2, line, new_x="LMARGIN", new_y="NEXT")


def build_resume_pdf(data):
    """data = dict with name, email, phone, location, linkedin, target_role, summary,
    skills (list), experience, projects, education, certifications -> returns PDF bytes"""
    pdf = ResumePDF(format="A4")
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, margin=16)
    pdf.set_title(f"{clean(data.get('name'))} - Resume")
    pdf.set_author(clean(data.get("name")))
    pdf.add_page()

    # Name + contact line
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 10, clean(data.get("name")) or "Your Name", new_x="LMARGIN", new_y="NEXT")
    if data.get("target_role"):
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 6, clean(data["target_role"]), new_x="LMARGIN", new_y="NEXT")
    contact = " | ".join(clean(data.get(k)) for k in ("email", "phone", "location", "linkedin") if data.get(k))
    if contact:
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, contact, new_x="LMARGIN", new_y="NEXT")

    if data.get("summary"):
        pdf.heading("Professional Summary")
        pdf.paragraph(data["summary"])

    skills = [clean(s) for s in data.get("skills", []) if clean(s)]
    if skills:
        pdf.heading("Skills")
        pdf.paragraph(", ".join(skills))

    for key, title in (("experience", "Experience"), ("projects", "Projects"),
                       ("education", "Education"), ("certifications", "Certifications")):
        if (data.get(key) or "").strip():
            pdf.heading(title)
            pdf.paragraph(data[key])

    return bytes(pdf.output())
