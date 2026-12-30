"""
Dependency-free pure-Python PDF 1.4 generator for ARTVERSE Monthly Progress Reports.
Generates genuine, crisp, black-and-white art academy PDF documents with typography,
metrics grid, horizontal progress bars, skills breakdown, weak areas, and goals.
"""


def _pdf_escape(text: str) -> str:
    s = str(text or "")
    # Keep printable Latin-1 / ASCII cleanly for built-in Helvetica/Times fonts
    replacements = {
        "—": "-",
        "–": "-",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "•": "*",
        "·": "-",
        "→": "->",
        "°": " deg",
        "…": "...",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    s = s.encode("ascii", "replace").decode("ascii")
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _wrap_lines(text: str, max_chars: int = 86) -> list:
    words = str(text or "").split()
    if not words:
        return []
    lines = []
    cur = words[0]
    for w in words[1:]:
        if len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


class SimplePDFCanvas:
    def __init__(self, width=612, height=792):
        self.width = width
        self.height = height
        self.pages = []
        self.current = []

    def new_page(self):
        if self.current:
            self.pages.append("\n".join(self.current))
        self.current = []

    def rect(self, x, y, w, h, fill_gray=None, stroke_gray=None, line_w=0.8):
        self.current.append(f"{line_w:.2f} w")
        if fill_gray is not None:
            self.current.append(f"{fill_gray:.2f} g")
        if stroke_gray is not None:
            self.current.append(f"{stroke_gray:.2f} G")
        op = "B" if (fill_gray is not None and stroke_gray is not None) else ("f" if fill_gray is not None else "S")
        self.current.append(f"{x:.1f} {y:.1f} {w:.1f} {h:.1f} re {op}")

    def line(self, x1, y1, x2, y2, stroke_gray=0.1, line_w=0.8):
        self.current.append(f"{line_w:.2f} w {stroke_gray:.2f} G {x1:.1f} {y1:.1f} m {x2:.1f} {y2:.1f} l S")

    def text(self, x, y, txt, size=10, font="F1", gray=0.08):
        self.current.append(
            f"BT {gray:.2f} g /{font} {size} Tf 1 0 0 1 {x:.1f} {y:.1f} Tm ({_pdf_escape(txt)}) Tj ET"
        )

    def build(self) -> bytes:
        if self.current:
            self.pages.append("\n".join(self.current))
            self.current = []

        # Objects: 1=Catalog, 2=Pages, 3=Helvetica, 4=Helvetica-Bold, 5=Times-Bold
        objects = []
        objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
        page_refs = []
        # Placeholder for Pages at index 1
        objects.append(b"")
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold >>")

        for content in self.pages:
            stream_bytes = content.encode("latin-1", "replace")
            content_id = len(objects) + 1
            objects.append(
                f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
                + stream_bytes
                + b"\nendstream"
            )
            page_id = len(objects) + 1
            page_refs.append(f"{page_id} 0 R")
            objects.append(
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.width} {self.height}] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> "
                f"/Contents {content_id} 0 R >>".encode("ascii")
            )

        kids = " ".join(page_refs)
        objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_refs)} >>".encode("ascii")

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(len(out))
            out.extend(f"{idx} 0 obj\n".encode("ascii"))
            out.extend(obj)
            out.extend(b"\nendobj\n")

        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            out.extend(f"{off:010d} 00000 n \n".encode("ascii"))

        out.extend(
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n".encode("ascii")
        )
        return bytes(out)


def build_monthly_report_pdf(report_data: dict) -> bytes:
    pdf = SimplePDFCanvas()
    margin = 48
    w = 612 - margin * 2

    # Header band
    pdf.rect(0, 712, 612, 80, fill_gray=0.07, stroke_gray=None)
    pdf.text(margin, 756, "ARTVERSE - THE ULTIMATE ART ACADEMY", size=9, font="F2", gray=0.72)
    pdf.text(margin, 732, f"Monthly Progress Report - {report_data.get('month_label', '')}", size=20, font="F3", gray=0.98)
    pdf.text(564 - 180, 734, f"Student: {report_data.get('student_name', 'Student')}", size=9, font="F1", gray=0.82)

    y = 682
    pdf.text(margin, y, "EXECUTIVE SUMMARY", size=10, font="F2", gray=0.35)
    pdf.line(margin, y - 5, margin + w, y - 5, stroke_gray=0.12, line_w=0.9)
    y -= 24

    kpis = [
        ("Overall Progress", f"{report_data.get('overall_progress_pct', 0):.1f}%"),
        ("Lessons Done (Month)", str(report_data.get("lessons_completed_month", 0))),
        ("Practice Hours", f"{report_data.get('practice_hours_month', 0):.1f} hrs"),
        ("Artworks Created", str(report_data.get("artworks_created_month", 0))),
    ]
    box_w = (w - 24) / 4
    for i, (label, val) in enumerate(kpis):
        bx = margin + i * (box_w + 8)
        pdf.rect(bx, y - 34, box_w, 44, fill_gray=0.96, stroke_gray=0.80, line_w=0.6)
        pdf.text(bx + 10, y - 6, label.upper(), size=7, font="F2", gray=0.42)
        pdf.text(bx + 10, y - 24, val, size=14, font="F2", gray=0.08)

    y -= 62
    pdf.text(
        margin,
        y,
        f"Active Level: {report_data.get('current_level', 'Level 1')}   |   "
        f"Current Streak: {report_data.get('streak_days', 0)} days   |   "
        f"Completed Courses: {report_data.get('courses_completed', 0)}",
        size=9,
        font="F1",
        gray=0.25,
    )

    # Skills breakdown with bar visuals
    y -= 32
    pdf.text(margin, y, "SKILL IMPROVEMENT SNAPSHOT", size=10, font="F2", gray=0.35)
    pdf.line(margin, y - 5, margin + w, y - 5, stroke_gray=0.12, line_w=0.9)
    y -= 20
    skills = report_data.get("skills", [])
    for sk in skills[:13]:
        if y < 90:
            pdf.new_page()
            y = 740
        pdf.text(margin, y, sk.get("label", ""), size=9, font="F1", gray=0.15)
        bar_x = margin + 150
        bar_w = 270
        score = max(0.0, min(100.0, float(sk.get("score", 0))))
        pdf.rect(bar_x, y - 1, bar_w, 8, fill_gray=0.91, stroke_gray=0.80, line_w=0.4)
        if score > 0:
            pdf.rect(bar_x, y - 1, bar_w * (score / 100.0), 8, fill_gray=0.15, stroke_gray=None)
        pdf.text(bar_x + bar_w + 14, y, f"{score:.0f}%", size=9, font="F2", gray=0.15)
        y -= 17

    # Weak areas & focus
    y -= 16
    if y < 180:
        pdf.new_page()
        y = 740
    pdf.text(margin, y, "PRIORITY WEAK AREAS TO STRENGTHEN", size=10, font="F2", gray=0.35)
    pdf.line(margin, y - 5, margin + w, y - 5, stroke_gray=0.12, line_w=0.9)
    y -= 18
    weak = report_data.get("weak_areas", [])
    if weak:
        for item in weak:
            pdf.text(margin + 6, y, f"- {item}", size=9.5, font="F1", gray=0.18)
            y -= 14
    else:
        pdf.text(margin + 6, y, "- Complete skill assessments and lessons to identify priority growth areas.", size=9.5, font="F1", gray=0.35)
        y -= 14

    # Completed courses & artworks
    y -= 16
    if y < 160:
        pdf.new_page()
        y = 740
    pdf.text(margin, y, "MEDIUM PROGRESS & ACTIVITY", size=10, font="F2", gray=0.35)
    pdf.line(margin, y - 5, margin + w, y - 5, stroke_gray=0.12, line_w=0.9)
    y -= 18
    meds = report_data.get("active_mediums", [])
    if meds:
        for mp in meds[:8]:
            pdf.text(margin + 6, y, f"{mp.get('name', '')}: {mp.get('progress_pct', 0):.1f}% ({mp.get('completed_lessons', 0)}/{mp.get('total_lessons', 0)} lessons)", size=9, font="F1", gray=0.18)
            y -= 14
    else:
        pdf.text(margin + 6, y, "No lessons completed in any medium yet during this period.", size=9, font="F1", gray=0.35)
        y -= 14

    # Next Month Goals
    y -= 16
    if y < 140:
        pdf.new_page()
        y = 740
    pdf.text(margin, y, "NEXT MONTH GOALS", size=10, font="F2", gray=0.35)
    pdf.line(margin, y - 5, margin + w, y - 5, stroke_gray=0.12, line_w=0.9)
    y -= 18
    goals_text = report_data.get("next_month_goals", "") or "Set your next month practice targets on the Monthly Reports page."
    for line in _wrap_lines(goals_text, 88)[:8]:
        pdf.text(margin + 6, y, line, size=9.5, font="F1", gray=0.18)
        y -= 14

    # Footer
    pdf.line(margin, 52, margin + w, 52, stroke_gray=0.75, line_w=0.6)
    pdf.text(margin, 38, "All metrics reflect verified database records inside ARTVERSE Academy. Zero fabricated progress.", size=8, font="F1", gray=0.45)

    return pdf.build()
