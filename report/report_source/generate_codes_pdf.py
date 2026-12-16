#!/usr/bin/env python3
"""
Generate report/Codes.pdf containing all main source code and configuration files
for the BDA End-Semester Project (P6: Airline Delay Analysis).
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted
)

BASE_DIR = Path(__file__).resolve().parents[2]
OUT_PDF = BASE_DIR / "report" / "Codes.pdf"


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(A4[0] - 1.4 * cm, 1.1 * cm, f"Page {doc.page}")
    canvas.drawString(1.4 * cm, 1.1 * cm, "BDA Project (P6: Airline Delay Analysis) — Complete Source Code Compendium")
    canvas.restoreState()


def wrap_code(text: str, max_chars: int = 102) -> str:
    wrapped_lines = []
    for line in text.splitlines():
        if len(line) <= max_chars:
            wrapped_lines.append(line)
        else:
            for i in range(0, len(line), max_chars):
                wrapped_lines.append(line[i:i + max_chars])
    return "\n".join(wrapped_lines)


def build_codes_pdf():
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=1.4 * cm,
        rightMargin=1.4 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
    )

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=14, spaceBefore=12, spaceAfter=6, textColor=colors.HexColor("#1f4e79"))
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=10.5, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2c5f8a"))
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=9.5, leading=13, spaceAfter=6)
    code_style = ParagraphStyle(
        "CodeBlock",
        fontName="Courier",
        fontSize=7.2,
        leading=9.2,
        backColor=colors.HexColor("#f5f7fa"),
        borderColor=colors.HexColor("#d0d7de"),
        borderWidth=0.5,
        borderPadding=6,
        leftIndent=2,
        rightIndent=2,
    )

    sections = [
        ("1. Java MapReduce Implementation", [
            ("mapreduce/pom.xml", "mapreduce/pom.xml"),
            ("DelaySumCountWritable.java (Custom Writable)", "mapreduce/src/main/java/com/airline/delay/DelaySumCountWritable.java"),
            ("CarrierDelayAvg.java (Job 1: Mapper, Combiner, Partitioner, Reducer, Counters)", "mapreduce/src/main/java/com/airline/delay/CarrierDelayAvg.java"),
            ("RouteFlightCount.java (Job 2: Route-Month Flight Count)", "mapreduce/src/main/java/com/airline/delay/RouteFlightCount.java"),
        ]),
        ("2. Apache Pig Scripts", [
            ("01_cancellations_analysis.pig", "pig/scripts/01_cancellations_analysis.pig"),
            ("02_carrier_airport_route_analysis.pig", "pig/scripts/02_carrier_airport_route_analysis.pig"),
        ]),
        ("3. Apache HiveQL Scripts", [
            ("01_create_tables_and_load.sql (DDL & 28-Partition Parquet Load)", "hive/scripts/01_create_tables_and_load.sql"),
            ("02_query_A_top5_routes.sql (Top 5 Delayed Routes per Carrier)", "hive/scripts/02_query_A_top5_routes.sql"),
            ("03_query_B_carrier_punctuality.sql (Carrier Punctuality)", "hive/scripts/03_query_B_carrier_punctuality.sql"),
            ("04_query_C1_worst_months.sql (Worst Months)", "hive/scripts/04_query_C1_worst_months.sql"),
            ("04_query_C2_worst_hours.sql (Worst Scheduled Departure Hours)", "hive/scripts/04_query_C2_worst_hours.sql"),
            ("05_query_D_top10_airports.sql (Top 10 Airports >= 10k Flights)", "hive/scripts/05_query_D_top10_airports.sql"),
            ("06_query_E1_yearly_full.sql (Year-wise Full Period)", "hive/scripts/06_query_E1_yearly_full.sql"),
            ("06_query_E2_yearly_jan_apr.sql (Fair Jan-Apr Comparison)", "hive/scripts/06_query_E2_yearly_jan_apr.sql"),
            ("07_query_F1_cancel_monthly.sql (Monthly Cancellations)", "hive/scripts/07_query_F1_cancel_monthly.sql"),
            ("07_query_F2_cancel_reasons.sql (Cancellation Reasons)", "hive/scripts/07_query_F2_cancel_reasons.sql"),
        ]),
        ("4. Python Preprocessing, Parquet Conversion & Visualization", [
            ("preprocess_flights.py", "python/preprocessing/preprocess_flights.py"),
            ("csv_to_parquet.py", "python/conversion/csv_to_parquet.py"),
            ("generate_charts.py", "python/visualization/generate_charts.py"),
        ]),
        ("5. Docker & Hadoop / Hive Configuration", [
            ("docker-compose.yml", "docker/docker-compose.yml"),
            ("core-site.xml", "docker/hadoop/core-site.xml"),
            ("hdfs-site.xml", "docker/hadoop/hdfs-site.xml"),
            ("yarn-site.xml", "docker/hadoop/yarn-site.xml"),
            ("mapred-site.xml", "docker/hadoop/mapred-site.xml"),
            ("hive-site.xml", "docker/hive/hive-site.xml"),
        ]),
        ("6. Automation & Onboarding Scripts", [
            ("run_all.sh", "run_all.sh"),
            ("scripts/download_data.sh", "scripts/download_data.sh"),
            ("scripts/setup_project.sh", "scripts/setup_project.sh"),
        ]),
    ]

    story = []
    story.append(Spacer(1, 1.8 * inch))
    story.append(Paragraph("BIG DATA ANALYTICS (BDA) END-SEMESTER PROJECT", ParagraphStyle("T1", parent=styles["Title"], fontSize=17, textColor=colors.HexColor("#1f4e79"))))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Project P6: Airline Delay Analysis", ParagraphStyle("T2", parent=styles["Title"], fontSize=22, textColor=colors.black)))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("Complete Source Code & Configuration Compendium", ParagraphStyle("T3", parent=styles["Normal"], fontSize=13, alignment=1, textColor=colors.HexColor("#444444"))))
    story.append(Spacer(1, 0.6 * inch))
    story.append(Paragraph(
        "This document compiles all core source code, Pig Latin scripts, HiveQL queries, Python preprocessing/Parquet/chart scripts, "
        "Docker Compose &amp; Hadoop/Hive XML configurations, and automation scripts used in the project.",
        body,
    ))
    story.append(PageBreak())

    for sec_title, files in sections:
        story.append(Paragraph(sec_title, h1))
        for label, rel_path in files:
            p = BASE_DIR / rel_path
            story.append(Paragraph(f"{label}  (<i>{rel_path}</i>)", h2))
            if p.exists():
                raw = p.read_text(encoding="utf-8", errors="replace")
                story.append(Preformatted(wrap_code(raw), code_style))
            else:
                story.append(Paragraph(f"File not found: {rel_path}", body))
            story.append(Spacer(1, 0.15 * inch))
        story.append(PageBreak())

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Generated {OUT_PDF} ({OUT_PDF.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_codes_pdf()
