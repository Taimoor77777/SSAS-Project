import os
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from ssas.database.db import get_connection
from ssas.agents.progress_tracker import (
    get_all_scores_for_student, compute_delta,
    get_cohort_summary, compute_trainer_impact_score,
    generate_narrative
)

WIDTH, HEIGHT = A4
DARK    = colors.HexColor("#1A1A2E")
PRIMARY = colors.HexColor("#4F46E5")
LIGHT   = colors.HexColor("#F8F9FA")
GRAY    = colors.HexColor("#6C757D")
GREEN   = colors.HexColor("#2ECC71")
RED     = colors.HexColor("#E74C3C")
WHITE   = colors.white

DIMENSIONS = [
    "communication", "teamwork", "adaptability", "leadership",
    "emotional_intelligence", "critical_thinking", "creative_thinking"
]

def S(name, **kw):
    return ParagraphStyle(name, **kw)

title_s  = S("T",  fontName="Helvetica-Bold", fontSize=16, textColor=DARK,    alignment=TA_CENTER, spaceAfter=4)
sub_s    = S("SU", fontName="Helvetica",       fontSize=10, textColor=GRAY,    alignment=TA_CENTER, spaceAfter=2)
h2_s     = S("H2", fontName="Helvetica-Bold",  fontSize=12, textColor=PRIMARY, spaceBefore=12, spaceAfter=4)
body_s   = S("B",  fontName="Helvetica",       fontSize=9.5,textColor=DARK,    leading=15, spaceAfter=4)
bold_s   = S("BO", fontName="Helvetica-Bold",  fontSize=9.5,textColor=DARK,    spaceAfter=2)
small_s  = S("SM", fontName="Helvetica",       fontSize=8,  textColor=GRAY,    spaceAfter=2)

def rule():
    return HRFlowable(width="100%", thickness=0.5, color=PRIMARY, spaceAfter=6)

def b(t): return f"<b>{t}</b>"

def header_footer(canvas, doc):
    canvas.saveState()
    if doc.page >= 1:
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(GRAY)
        canvas.drawString(2*cm, HEIGHT - 1.2*cm, "SSAS — Soft Skills Assessment System")
        canvas.drawRightString(WIDTH - 2*cm, HEIGHT - 1.2*cm, f"Generated: {date.today()}")
        canvas.setStrokeColor(colors.HexColor("#DEE2E6"))
        canvas.setLineWidth(0.4)
        canvas.line(2*cm, HEIGHT - 1.4*cm, WIDTH - 2*cm, HEIGHT - 1.4*cm)
        canvas.line(2*cm, 1.5*cm, WIDTH - 2*cm, 1.5*cm)
        canvas.drawRightString(WIDTH - 2*cm, 1.1*cm, f"Page {doc.page}")
    canvas.restoreState()

def score_color(val: float):
    if val >= 4:   return colors.HexColor("#2ECC71")
    elif val >= 3: return colors.HexColor("#F39C12")
    else:          return colors.HexColor("#E74C3C")

# ── Report 1: Per-Student ──────────────────────────────────────
def generate_student_report(student_id: str, output_dir: str = "data/reports") -> str:
    os.makedirs(output_dir, exist_ok=True)

    # Get student name
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM students WHERE id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        print(f"Student {student_id} not found.")
        return ""

    name = row[0]
    rows = get_all_scores_for_student(student_id)
    deltas = compute_delta(student_id)
    narrative = generate_narrative(student_id, name)

    filename = f"{output_dir}/{name.replace(' ', '_')}_report_{date.today()}.pdf"
    doc = SimpleDocTemplate(
        filename, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2.2*cm, bottomMargin=2*cm
    )
    story = []

    # Header
    story.append(Paragraph("SSAS Progress Report", title_s))
    story.append(Paragraph(f"Student: {name}", sub_s))
    story.append(Paragraph(f"Report Date: {date.today()}  |  Sessions Completed: {len(rows)}", sub_s))
    story.append(rule())

    if not rows:
        story.append(Paragraph("No session data available yet.", body_s))
        doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
        return filename

    # Latest scores
    latest = rows[-1]
    story.append(Paragraph("Latest Session Scores", h2_s))

    score_data = [
        [Paragraph(b("Dimension"), bold_s),
         Paragraph(b("Score / 5"), bold_s),
         Paragraph(b("Band"), bold_s)]
    ]
    dim_values = list(latest[2:9])
    bands = {5: "Excellent", 4: "Good", 3: "Average", 2: "Weak", 1: "Very Weak"}

    for dim, val in zip(DIMENSIONS, dim_values):
        band_label = "Excellent" if val >= 4.5 else \
                     "Good"      if val >= 3.5 else \
                     "Average"   if val >= 2.5 else \
                     "Weak"      if val >= 1.5 else "Very Weak"
        score_data.append([
            Paragraph(dim.replace("_", " ").title(), body_s),
            Paragraph(str(round(val, 2)), body_s),
            Paragraph(band_label, body_s)
        ])

    overall = latest[9]
    score_data.append([
        Paragraph(b("Overall"), bold_s),
        Paragraph(b(str(round(overall, 2))), bold_s),
        Paragraph("", body_s)
    ])

    st = Table(score_data, colWidths=[7*cm, 4*cm, 4.5*cm])
    st.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("ROWBACKGROUNDS",(0, 1), (-1, -2), [LIGHT, WHITE]),
        ("BACKGROUND",    (0, -1),(-1, -1), colors.HexColor("#EEF2FF")),
        ("FONTNAME",      (0, -1),(-1, -1), "Helvetica-Bold"),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("GRID",          (0, 0), (-1, -1), 0.3, colors.HexColor("#DEE2E6")),
    ]))
    story.append(st)
    story.append(Spacer(1, 0.3*cm))

    # Progress delta
    if deltas:
        story.append(Paragraph("Improvement (First → Latest Session)", h2_s))
        delta_data = [[
            Paragraph(b("Dimension"), bold_s),
            Paragraph(b("First"), bold_s),
            Paragraph(b("Latest"), bold_s),
            Paragraph(b("Change"), bold_s),
            Paragraph(b("Change %"), bold_s),
        ]]
        for dim, data in deltas.items():
            if dim == "overall":
                continue
            change = data["delta"]
            change_str = f"+{change}" if change > 0 else str(change)
            delta_data.append([
                Paragraph(dim.replace("_", " ").title(), body_s),
                Paragraph(str(data["first"]), body_s),
                Paragraph(str(data["latest"]), body_s),
                Paragraph(change_str, body_s),
                Paragraph(f"{data['delta_%']}%", body_s),
            ])
        dt = Table(delta_data, colWidths=[5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 3*cm])
        dt.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), PRIMARY),
            ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [LIGHT, WHITE]),
            ("TOPPADDING",    (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING",   (0, 0), (-1, -1), 10),
            ("GRID",          (0, 0), (-1, -1), 0.3, colors.HexColor("#DEE2E6")),
        ]))
        story.append(dt)
        story.append(Spacer(1, 0.3*cm))

    # Session history
    if len(rows) > 1:
        story.append(Paragraph("Session History", h2_s))
        hist_data = [[
            Paragraph(b("Date"), bold_s),
            Paragraph(b("Type"), bold_s),
            Paragraph(b("Overall"), bold_s),
        ]]
        for r in rows:
            hist_data.append([
                Paragraph(str(r[0]), body_s),
                Paragraph(str(r[1]), body_s),
                Paragraph(str(round(r[9], 2)), body_s),
            ])
        ht = Table(hist_data, colWidths=[5*cm, 5*cm, 5.5*cm])
        ht.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), PRIMARY),
            ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [LIGHT, WHITE]),
            ("TOPPADDING",    (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING",   (0, 0), (-1, -1), 10),
            ("GRID",          (0, 0), (-1, -1), 0.3, colors.HexColor("#DEE2E6")),
        ]))
        story.append(ht)
        story.append(Spacer(1, 0.3*cm))

    # Narrative
    story.append(Paragraph("AI Observations", h2_s))
    for line in narrative:
        story.append(Paragraph(f"• {line}", body_s))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Student report saved: {filename}")
    return filename

# ── Report 2: Full Cohort ──────────────────────────────────────
def generate_cohort_report(output_dir: str = "data/reports") -> str:
    os.makedirs(output_dir, exist_ok=True)

    filename = f"{output_dir}/cohort_report_{date.today()}.pdf"
    doc = SimpleDocTemplate(
        filename, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2.2*cm, bottomMargin=2*cm
    )
    story = []

    # Header
    story.append(Paragraph("SSAS Cohort Report", title_s))
    story.append(Paragraph(f"Report Date: {date.today()}", sub_s))
    story.append(rule())

    # Trainer impact score
    impact = compute_trainer_impact_score()
    story.append(Paragraph("Trainer Impact Score", h2_s))
    story.append(Paragraph(
        f"Overall impact score across all students and sessions: "
        f"{b(str(impact))} / 5",
        body_s
    ))
    story.append(Spacer(1, 0.2*cm))

    # Cohort summary table
    summary = get_cohort_summary()
    if not summary:
        story.append(Paragraph("No student data available.", body_s))
    else:
        story.append(Paragraph("Student Improvement Ranking", h2_s))
        table_data = [[
            Paragraph(b("Name"), bold_s),
            Paragraph(b("Sessions"), bold_s),
            Paragraph(b("Latest Overall"), bold_s),
            Paragraph(b("Improvement"), bold_s),
        ]]
        for s in summary:
            imp = s["improvement"]
            imp_str = f"+{imp}" if imp > 0 else str(imp)
            table_data.append([
                Paragraph(s["name"], body_s),
                Paragraph(str(s["sessions"]), body_s),
                Paragraph(str(s["latest_overall"]), body_s),
                Paragraph(imp_str, body_s),
            ])

        ct = Table(table_data, colWidths=[6*cm, 3*cm, 3.5*cm, 3*cm])
        ct.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), PRIMARY),
            ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [LIGHT, WHITE]),
            ("TOPPADDING",    (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING",   (0, 0), (-1, -1), 10),
            ("GRID",          (0, 0), (-1, -1), 0.3, colors.HexColor("#DEE2E6")),
        ]))
        story.append(ct)
        story.append(Spacer(1, 0.3*cm))

        # At risk students
        at_risk = [s for s in summary if s["improvement"] <= 0]
        if at_risk:
            story.append(Paragraph("⚠️ Students At Risk (No Improvement)", h2_s))
            for s in at_risk:
                story.append(Paragraph(
                    f"• {s['name']} — {s['sessions']} sessions, overall: {s['latest_overall']}", body_s
                ))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Cohort report saved: {filename}")
    return filename

# ── Test ───────────────────────────────────────────────────────
if __name__ == "__main__":
    from ssas.agents.roster_importer import list_students
    students = list_students()
    if students:
        generate_student_report(students[0][0])
    generate_cohort_report()