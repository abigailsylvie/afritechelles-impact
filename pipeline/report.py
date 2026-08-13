from fpdf import FPDF
import csv
import os
from datetime import datetime
import matplotlib.pyplot as plt
from pipeline.storage import get_summary

def safe_text(text):
    if text is None:
        return ""
    replacements = {
        "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
        "\u2013": "-", "\u2014": "-", "\u2026": "...",
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    return text

def make_chart(summary, chart_path="chart.png"):
    labels = [(s.capitalize() if s else "Unspecified") for s, _ in summary]
    counts = [c for _, c in summary]

    plt.figure(figsize=(5, 3))
    plt.bar(labels, counts, color="#b45cae")
    plt.title("Members by Status")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

def generate_report(rejected_records=None):
    summary = get_summary()
    make_chart(summary)

    pdf = FPDF()
    pdf.add_page()

    logo_path = os.path.join("static", "logo.png")
    if os.path.exists(logo_path):
        pdf.image(logo_path, x=10, y=8, w=22)
        pdf.set_xy(38, 12)
    else:
        pdf.set_xy(10, 12)

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "AfriTechElles - Community Data Report", ln=True)

    pdf.set_x(10)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)
    pdf.ln(6)

    total = sum(count for _, count in summary)
    rejected_count = len(rejected_records) if rejected_records else 0

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"Total members: {total}", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, f"Rejected/invalid rows: {rejected_count}", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 11)
    for status, count in summary:
        label = status.capitalize() if status else "Unspecified"
        pdf.cell(0, 8, safe_text(f"{label}: {count}"), ln=True)

    pdf.ln(8)
    pdf.image("chart.png", w=150)

    pdf.set_y(-20)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 10, "Generated automatically by the AfriTechElles data pipeline", align="C")

    pdf.output("report.pdf")

    if rejected_records:
        with open("rejected.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["original_record", "errors"])
            for r in rejected_records:
                writer.writerow([r["record"], "; ".join(r["errors"])])