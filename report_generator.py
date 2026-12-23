
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def generate_pdf_report(analysis, match_result):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph("AI Resume Analysis Report", styles["Title"])
    )

    content.append(Spacer(1, 20))

    name = analysis.get("candidate_name") or "Not provided"

    content.append(
        Paragraph(f"<b>Candidate:</b> {name}", styles["Normal"])
    )

    content.append(Spacer(1, 15))

    score = match_result.get("match_percentage", 0)

    content.append(
        Paragraph(
            f"<b>Job Matching Score:</b> {score}%",
            styles["Heading2"]
        )
    )

    content.append(Spacer(1, 15))

    def add_section(title, items):
        content.append(Paragraph(title, styles["Heading2"]))

        if items:
            for item in items:
                safe_item = str(item).replace("&", "&amp;")
                content.append(
                    Paragraph(f"• {safe_item}", styles["Normal"])
                )
        else:
            content.append(
                Paragraph("Not available", styles["Normal"])
            )

        content.append(Spacer(1, 10))

    add_section(
        "Matched Skills",
        match_result.get("matched_skills", [])
    )

    add_section(
        "Missing Skills",
        match_result.get("missing_skills", [])
    )

    add_section("Strengths", analysis.get("strengths", []))

    add_section("Weaknesses", analysis.get("weaknesses", []))

    add_section(
        "Improvement Suggestions",
        analysis.get("improvement_suggestions", [])
    )

    document.build(content)

    buffer.seek(0)

    return buffer.getvalue()
