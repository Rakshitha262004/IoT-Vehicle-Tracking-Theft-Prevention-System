"""
IoT Vehicle Tracking & Theft Prevention System
Main entry point — runs full simulation loop

Usage:
  python main.py
  python main.py --scenario stolen
  python main.py --scenario geofence
"""

import time
import argparse
import sys
import os

# ── Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from python_simulation.gps_simulator import GPSSimulator
from python_simulation.cloud_uploader import upload_to_thingspeak
from python_simulation.alert_system import send_alert_email
from python_simulation.logger import init_log, log_reading
from python_simulation.map_generator import generate_map
from python_simulation.report_generator import generate_pdf_report

# ──────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────
SIMULATION_READINGS = 30          # How many GPS points to generate
INTERVAL_SECONDS = 2              # Delay between readings
THINGSPEAK_RATE_LIMIT = 15        # ThingSpeak free tier: 1 update/15s

def run_simulation(scenario="normal"):
    """
    Run the full IoT tracking simulation.
    
    Flow:
      1. Initialize GPS simulator
      2. Loop: get reading → log → upload → check alerts
      3. After loop: generate map + PDF report
    """
    print("\n" + "="*60)
    print("  IoT Vehicle Tracking & Theft Prevention System")
    print("="*60)
    print(f"  Scenario  : {scenario.upper()}")
    print(f"  Readings  : {SIMULATION_READINGS}")
    print(f"  Interval  : {INTERVAL_SECONDS}s")
    print("="*60 + "\n")

    # Initialize
    init_log()
    sim = GPSSimulator()
    sim.set_scenario(scenario)

    upload_counter = 0

    for i in range(SIMULATION_READINGS):
        reading = sim.get_next_reading()

        # ── Print to console
        status_icon = "🔴" if reading["alert"] != "NONE" else "🟢"
        print(f"{status_icon} [{i+1:02d}/{SIMULATION_READINGS}] "
              f"{reading['timestamp']} | "
              f"Lat: {reading['latitude']} "
              f"Lon: {reading['longitude']} | "
              f"Speed: {reading['speed_kmh']} km/h | "
              f"Alert: {reading['alert']}")

        if reading["alert"] != "NONE":
            print(f"     📍 Maps: {reading['google_maps_url']}")

        # ── Log to CSV (every reading)
        log_reading(reading)

        # ── Send email alert if needed
        send_alert_email(reading)

        # ── Upload to ThingSpeak (rate limited)
        upload_counter += INTERVAL_SECONDS
        if upload_counter >= THINGSPEAK_RATE_LIMIT:
            upload_to_thingspeak(reading)
            upload_counter = 0

        time.sleep(INTERVAL_SECONDS)

    # ── Post-simulation outputs
    print("\n" + "─"*60)
    print("Simulation complete. Generating outputs...")
    print("─"*60)

    generate_map()
    generate_pdf_report()

    print("\n✅ All outputs saved to outputs/ folder")
    print("📊 Open outputs/vehicle_map.html in browser for interactive map")
    print("📄 Open outputs/vehicle_report.pdf for full report")
    print("📁 Check data/location_history.csv for raw data\n")


def run_all_scenarios():
    """Run all 4 scenarios back-to-back for demo"""
    for scenario in ["parked", "normal", "geofence", "stolen"]:
        print(f"\n\n{'#'*60}")
        print(f"  RUNNING SCENARIO: {scenario.upper()}")
        print(f"{'#'*60}")
        sim = GPSSimulator()
        sim.set_scenario(scenario)

        init_log()
        for i in range(8):
            reading = sim.get_next_reading()
            log_reading(reading)
            icon = "🔴" if reading["alert"] != "NONE" else "🟢"
            print(f"  {icon} {reading['timestamp']} | "
                  f"Alert: {reading['alert']:20s} | "
                  f"Dist: {reading['distance_from_home_km']} km")
            time.sleep(0.3)

    generate_map()
    generate_pdf_report()
    print("\n✅ All scenario outputs generated!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="IoT Vehicle Tracking Simulation"
    )
    parser.add_argument(
        "--scenario",
        choices=["parked", "normal", "stolen", "geofence", "all"],
        default="all",
        help="Simulation scenario (default: all)"
    )
    args = parser.parse_args()

    if args.scenario == "all":
        run_all_scenarios()
    else:
        run_simulation(args.scenario)