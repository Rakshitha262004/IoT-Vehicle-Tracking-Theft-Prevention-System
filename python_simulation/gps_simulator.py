"""
GPS Simulator
Generates realistic GPS coordinates simulating:
  - Normal vehicle movement
  - Parked state
  - Theft scenario (sudden movement at night)
  - Geofence breach
"""

import time
import random
import math
from datetime import datetime

# ──────────────────────────────────────────────
# HOME BASE COORDINATES (Bengaluru - ACS College area)
# ──────────────────────────────────────────────
HOME_LAT = 12.9141
HOME_LON = 77.6101
GEOFENCE_RADIUS_KM = 0.5  # 500 meters safe zone

class GPSSimulator:
    def __init__(self):
        self.current_lat = HOME_LAT
        self.current_lon = HOME_LON
        self.speed = 0.0
        self.scenario = "parked"
        self.step = 0

    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance in km between two GPS coordinates
        using the Haversine formula.
        """
        R = 6371  # Earth's radius in km
        d_lat = math.radians(lat2 - lat1)
        d_lon = math.radians(lon2 - lon1)
        a = (math.sin(d_lat / 2) ** 2 +
             math.cos(math.radians(lat1)) *
             math.cos(math.radians(lat2)) *
             math.sin(d_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def is_inside_geofence(self):
        """Returns True if vehicle is within safe zone"""
        dist = self.haversine_distance(
            HOME_LAT, HOME_LON,
            self.current_lat, self.current_lon
        )
        return dist <= GEOFENCE_RADIUS_KM

    def set_scenario(self, scenario):
        """
        Scenarios:
          'parked'     - Vehicle stationary at home
          'normal'     - Normal driving within geofence
          'stolen'     - Vehicle moving fast in wrong direction
          'geofence'   - Vehicle slowly drifting out of zone
        """
        self.scenario = scenario
        self.step = 0

    def get_next_reading(self):
        """Generate next GPS coordinate based on scenario"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hour = datetime.now().hour

        if self.scenario == "parked":
            # Tiny GPS drift to simulate real parked behavior
            self.current_lat = HOME_LAT + random.uniform(-0.0001, 0.0001)
            self.current_lon = HOME_LON + random.uniform(-0.0001, 0.0001)
            self.speed = random.uniform(0, 0.5)
            status = "PARKED"
            alert = "NONE"

        elif self.scenario == "normal":
            # Simulate slow driving in a small circle
            angle = self.step * 10  # degrees
            radius = 0.002  # ~200 meters
            self.current_lat = HOME_LAT + radius * math.cos(math.radians(angle))
            self.current_lon = HOME_LON + radius * math.sin(math.radians(angle))
            self.speed = random.uniform(20, 40)  # km/h
            self.step += 1
            status = "MOVING"
            alert = "NONE"

        elif self.scenario == "stolen":
            # Simulate theft - fast movement away from home
            self.current_lat += random.uniform(0.002, 0.005)  # moving north fast
            self.current_lon += random.uniform(0.002, 0.005)  # moving east fast
            self.speed = random.uniform(60, 90)
            status = "THEFT_DETECTED"
            alert = "THEFT_ALERT"

        elif self.scenario == "geofence":
            # Gradually drift outside geofence
            self.current_lat += 0.001
            self.current_lon += 0.001
            self.speed = random.uniform(10, 30)
            status = "MOVING"
            inside = self.is_inside_geofence()
            alert = "NONE" if inside else "GEOFENCE_BREACH"

        else:
            status = "UNKNOWN"
            alert = "NONE"

        inside = self.is_inside_geofence()
        distance_from_home = self.haversine_distance(
            HOME_LAT, HOME_LON,
            self.current_lat, self.current_lon
        )

        return {
            "timestamp": timestamp,
            "latitude": round(self.current_lat, 6),
            "longitude": round(self.current_lon, 6),
            "speed_kmh": round(self.speed, 2),
            "status": status,
            "alert": alert,
            "inside_geofence": inside,
            "distance_from_home_km": round(distance_from_home, 4),
            "google_maps_url": (
                f"https://www.google.com/maps?q="
                f"{self.current_lat},{self.current_lon}"
            )
        }


# ──────────────────────────────────────────────
# Standalone test
# ──────────────────────────────────────────────
if __name__ == "__main__":
    sim = GPSSimulator()
    scenarios = ["parked", "normal", "geofence", "stolen"]

    for scenario in scenarios:
        print(f"\n{'='*50}")
        print(f"SCENARIO: {scenario.upper()}")
        print('='*50)
        sim.set_scenario(scenario)
        for i in range(5):
            reading = sim.get_next_reading()
            print(f"[{reading['timestamp']}] "
                  f"Lat:{reading['latitude']} "
                  f"Lon:{reading['longitude']} "
                  f"Speed:{reading['speed_kmh']} km/h "
                  f"Alert:{reading['alert']}")
            time.sleep(0.5)