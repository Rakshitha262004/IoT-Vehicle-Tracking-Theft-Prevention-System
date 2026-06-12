"""
PDF Report Generator
Creates a professional location history report using FPDF.
"""

import os
import pandas as pd
from fpdf import FPDF
from datetime import datetime

def generate_pdf_report():
    """Generate PDF report from location history CSV"""
    log_file = "data/location_history.csv"

    if not os.path.exists(log_file):
        print("❌ No data to generate report from.")
        return

    df = pd.read_csv(log_file)

    if df.empty:
        print("❌ CSV is empty.")
        return

    pdf = FPDF()
    pdf.add_page()

    # ── Title
    pdf.set_font("Arial", "B", 18)
    pdf.set_fill_color(26, 26, 46)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 15, "IoT Vehicle Tracking Report", ln=True, align="C")

    # ── Subtitle
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8,
             f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
             ln=True, align="C")
    pdf.ln(5)

    # ── Summary Box
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "Trip Summary", ln=True)
    pdf.set_font("Arial", "", 10)

    total = len(df)
    alerts = len(df[df["alert"] != "NONE"])
    theft = len(df[df["alert"] == "THEFT_ALERT"])
    breach = len(df[df["alert"] == "GEOFENCE_BREACH"])
    max_speed = df["speed_kmh"].max()

    summary_lines = [
        f"Total Readings    : {total}",
        f"Total Alerts      : {alerts}",
        f"Theft Alerts      : {theft}",
        f"Geofence Breaches : {breach}",
        f"Max Speed         : {max_speed} km/h",
    ]
    for line in summary_lines:
        pdf.cell(0, 7, line, ln=True)

    pdf.ln(5)

    # ── Table Header
    pdf.set_font("Arial", "B", 9)
    pdf.set_fill_color(200, 200, 200)
    headers = ["Timestamp", "Latitude", "Longitude", "Speed", "Status", "Alert"]
    widths  = [45, 28, 28, 18, 30, 30]

    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, border=1, fill=True, align="C")
    pdf.ln()

    # ── Table Rows
    pdf.set_font("Arial", "", 8)
    for _, row in df.iterrows():
        alert = str(row["alert"])

        # Highlight alert rows
        if alert == "THEFT_ALERT":
            pdf.set_fill_color(255, 180, 180)
            fill = True
        elif alert == "GEOFENCE_BREACH":
            pdf.set_fill_color(255, 220, 150)
            fill = True
        else:
            fill = False

        values = [
            str(row["timestamp"])[:19],
            str(row["latitude"]),
            str(row["longitude"]),
            str(row["speed_kmh"]),
            str(row["status"])[:12],
            alert[:15]
        ]
        for val, w in zip(values, widths):
            pdf.cell(w, 7, val, border=1, fill=fill, align="C")
        pdf.ln()

    os.makedirs("outputs", exist_ok=True)
    out_path = "outputs/vehicle_report.pdf"
    pdf.output(out_path)
    print(f"📄 PDF report saved: {out_path}")
    return out_path