from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE_DIR = Path(__file__).resolve().parents[1]
EXPORT_DIR = BASE_DIR / "exports"
EXPORT_DIR.mkdir(exist_ok=True)


def reports_to_dataframe(reports):
    return pd.DataFrame(
        [
            {
                "Road": r.road_name,
                "Description": r.description,
                "Severity": r.severity,
                "Votes": r.votes,
                "Status": r.status,
                "Latitude": r.latitude,
                "Longitude": r.longitude,
                "Created": r.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for r in reports
        ]
    )


def generate_complaint_pdf(reports, group_id: str) -> str:
    path = EXPORT_DIR / f"roadvoice_complaint_{group_id[:8]}.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=36, leftMargin=36)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("RoadVoice Community Complaint", styles["Title"]),
        Paragraph(f"Locality group: {group_id}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph(
            "This report summarizes road damage issues supported by residents.",
            styles["BodyText"],
        ),
        Spacer(1, 12),
    ]

    table_data = [["Road", "Severity", "Votes", "Status", "Location"]]
    for r in reports:
        table_data.append(
            [
                r.road_name[:24],
                r.severity,
                str(r.votes),
                r.status,
                f"{r.latitude:.5f}, {r.longitude:.5f}",
            ]
        )
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.extend([table, Spacer(1, 12)])

    for r in reports[:6]:
        story.append(Paragraph(f"{r.road_name} - {r.severity}", styles["Heading3"]))
        story.append(Paragraph(r.description, styles["BodyText"]))
        if r.image_path and Path(r.image_path).exists():
            story.append(Image(r.image_path, width=220, height=150))
        story.append(Spacer(1, 10))

    doc.build(story)
    return str(path)

