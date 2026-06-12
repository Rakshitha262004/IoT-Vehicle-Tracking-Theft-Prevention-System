"""
CSV Logger
Appends each GPS reading to location_history.csv
"""

import csv
import os

LOG_FILE = "data/location_history.csv"

HEADERS = [
    "timestamp", "latitude", "longitude", "speed_kmh",
    "status", "alert", "inside_geofence",
    "distance_from_home_km", "google_maps_url"
]

def init_log():
    """Create data/ folder and CSV file with headers if not exists"""
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
        print(f"📁 Log file created: {LOG_FILE}")

def log_reading(reading):
    """Append a GPS reading dict to CSV"""
    row = {key: reading.get(key, "") for key in HEADERS}
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writerow(row)