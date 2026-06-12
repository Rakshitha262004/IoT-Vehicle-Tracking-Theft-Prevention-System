"""
Map Generator
Creates a Folium HTML map from CSV location history.
Adds:
  - Vehicle path (polyline)
  - Color-coded markers (green=safe, red=alert)
  - Home base marker
  - Geofence circle
"""

import folium
import pandas as pd
import os

HOME_LAT = 12.9141
HOME_LON = 77.6101
GEOFENCE_RADIUS_M = 500

def generate_map():
    """Read CSV and generate interactive HTML map"""
    log_file = "data/location_history.csv"

    if not os.path.exists(log_file):
        print("❌ No location data found. Run main.py first.")
        return

    df = pd.read_csv(log_file)

    if df.empty:
        print("❌ CSV is empty.")
        return

    # Create map centered on home base
    m = folium.Map(
        location=[HOME_LAT, HOME_LON],
        zoom_start=15,
        tiles="CartoDB dark_matter"  # Dark theme
    )

    # Draw geofence circle
    folium.Circle(
        location=[HOME_LAT, HOME_LON],
        radius=GEOFENCE_RADIUS_M,
        color="#00d4ff",
        fill=True,
        fill_opacity=0.1,
        popup="Safe Geofence Zone"
    ).add_to(m)

    # Home base marker
    folium.Marker(
        location=[HOME_LAT, HOME_LON],
        popup="🏠 Home Base",
        icon=folium.Icon(color="blue", icon="home")
    ).add_to(m)

    # Draw path
    coords = list(zip(df["latitude"], df["longitude"]))
    if len(coords) > 1:
        folium.PolyLine(
            coords,
            color="#00d4ff",
            weight=2.5,
            opacity=0.8
        ).add_to(m)

    # Add markers for each reading
    for _, row in df.iterrows():
        color = "red" if row["alert"] != "NONE" else "green"
        icon_symbol = "warning-sign" if row["alert"] != "NONE" else "ok-circle"

        popup_html = f"""
        <b>Time:</b> {row['timestamp']}<br>
        <b>Speed:</b> {row['speed_kmh']} km/h<br>
        <b>Status:</b> {row['status']}<br>
        <b>Alert:</b> {row['alert']}<br>
        <a href="{row['google_maps_url']}" target="_blank">📍 Google Maps</a>
        """

        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=folium.Popup(popup_html, max_width=250),
            icon=folium.Icon(color=color, icon=icon_symbol)
        ).add_to(m)

    os.makedirs("outputs", exist_ok=True)
    map_file = "outputs/vehicle_map.html"
    m.save(map_file)
    print(f"🗺️  Map saved: {map_file}")
    return map_file