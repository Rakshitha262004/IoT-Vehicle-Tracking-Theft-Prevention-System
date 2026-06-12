"""
Alert System
Sends email alerts when theft or geofence breach detected.
Uses Gmail SMTP with App Password.
"""

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

SENDER = os.getenv("EMAIL_SENDER", "")
PASSWORD = os.getenv("EMAIL_PASSWORD", "")
RECEIVER = os.getenv("EMAIL_RECEIVER", "")

_last_alert_type = None  # Prevent duplicate alerts

def send_alert_email(reading):
    """
    Send HTML email alert with vehicle location and Google Maps link.
    Only sends if alert type has changed (avoids spam).
    """
    global _last_alert_type

    alert = reading.get("alert", "NONE")

    # Skip if no alert or same alert as before
    if alert == "NONE" or alert == _last_alert_type:
        return

    _last_alert_type = alert

    if not SENDER or not PASSWORD:
        print(f"⚠️  Email not configured. Alert would be: {alert}")
        print(f"    Location: {reading['google_maps_url']}")
        return

    subject = ""
    color = ""
    if alert == "THEFT_ALERT":
        subject = "🚨 VEHICLE THEFT ALERT - Immediate Action Required"
        color = "#FF0000"
    elif alert == "GEOFENCE_BREACH":
        subject = "⚠️ Geofence Breach Detected"
        color = "#FF8C00"

    html_body = f"""
    <html>
    <body style="font-family: Arial; background: #1a1a2e; color: white; padding: 20px;">
        <div style="background: {color}; padding: 15px; border-radius: 10px;">
            <h2>{subject}</h2>
        </div>
        <table style="margin-top: 20px; width: 100%;">
            <tr><td><b>Timestamp</b></td><td>{reading['timestamp']}</td></tr>
            <tr><td><b>Latitude</b></td><td>{reading['latitude']}</td></tr>
            <tr><td><b>Longitude</b></td><td>{reading['longitude']}</td></tr>
            <tr><td><b>Speed</b></td><td>{reading['speed_kmh']} km/h</td></tr>
            <tr><td><b>Status</b></td><td>{reading['status']}</td></tr>
            <tr><td><b>Distance from Home</b></td>
                <td>{reading['distance_from_home_km']} km</td></tr>
        </table>
        <br>
        <a href="{reading['google_maps_url']}"
           style="background: #00d4ff; color: black;
                  padding: 10px 20px; border-radius: 5px;
                  text-decoration: none; font-weight: bold;">
            📍 View on Google Maps
        </a>
        <p style="margin-top: 30px; color: #aaa; font-size: 12px;">
            IoT Vehicle Tracking System — Auto Alert
        </p>
    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SENDER
    msg["To"] = RECEIVER
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER, PASSWORD)
            server.sendmail(SENDER, RECEIVER, msg.as_string())
        print(f"📧 Alert email sent: {alert}")
    except Exception as e:
        print(f"❌ Email failed: {e}")