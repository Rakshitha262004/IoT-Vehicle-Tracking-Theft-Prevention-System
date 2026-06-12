"""
ThingSpeak Cloud Uploader
Sends GPS data to ThingSpeak IoT Cloud
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv()

THINGSPEAK_URL = "https://api.thingspeak.com/update"
API_KEY = os.getenv("THINGSPEAK_API_KEY", "DEMO_KEY")

def upload_to_thingspeak(reading):
    """
    Upload one GPS reading to ThingSpeak.
    Fields:
      field1 = latitude
      field2 = longitude
      field3 = speed_kmh
      field4 = inside_geofence (1/0)
      field5 = alert_code (0=none, 1=geofence, 2=theft)
    """
    alert_code = 0
    if reading["alert"] == "GEOFENCE_BREACH":
        alert_code = 1
    elif reading["alert"] == "THEFT_ALERT":
        alert_code = 2

    payload = {
        "api_key": API_KEY,
        "field1": reading["latitude"],
        "field2": reading["longitude"],
        "field3": reading["speed_kmh"],
        "field4": 1 if reading["inside_geofence"] else 0,
        "field5": alert_code
    }

    try:
        response = requests.get(THINGSPEAK_URL, params=payload, timeout=10)
        if response.status_code == 200 and response.text != "0":
            print(f"✅ Uploaded to ThingSpeak | Entry: {response.text}")
            return True
        else:
            print(f"⚠️  ThingSpeak upload failed: {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False