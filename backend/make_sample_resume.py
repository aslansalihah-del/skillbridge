"""Creates sample_resume.pdf (a demo resume for the presentation). Run: python make_sample_resume.py"""
import os

from fpdf import FPDF

LINES = [
    ("B", 18, "Arjun Menon"),
    ("", 10, "arjun.menon.demo@example.com | +91 98765 43210 | Kochi, Kerala"),
    ("B", 12, "Summary"),
    ("", 10, "Final-year B.Tech Computer Science student who enjoys turning data into insights."),
    ("B", 12, "Skills"),
    ("", 10, "Python, Excel, HTML, CSS, Communication, Teamwork, Problem Solving"),
    ("B", 12, "Projects"),
    ("", 10, "- Student Attendance Analyzer: Python script that summarises attendance from Excel sheets."),
    ("", 10, "- Personal portfolio website built with HTML and CSS."),
    ("B", 12, "Experience"),
    ("", 10, "- Intern, Campus IT Cell (2 months): maintained Excel reports and helped students with IT issues."),
    ("B", 12, "Education"),
    ("", 10, "B.Tech in Computer Science and Engineering, 2023 - 2027, CGPA 8.1"),
    ("B", 12, "Certifications"),
    ("", 10, "- Python Basics (online course)"),
]

pdf = FPDF()
pdf.add_page()
pdf.set_margins(18, 16, 18)
for style, size, text in LINES:
    pdf.set_font("Helvetica", style, size)
    if style == "B" and size == 12:
        pdf.ln(3)
    pdf.multi_cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sample_resume.pdf")
pdf.output(out)
print("Saved", os.path.abspath(out))
