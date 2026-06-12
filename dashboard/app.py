"""
Streamlit Live Dashboard
IoT Vehicle Tracking & Theft Prevention System

Run: streamlit run dashboard/app.py
"""

import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import os
import time
from datetime import datetime
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from python_simulation.gps_simulator import GPSSimulator
from python_simulation.logger import init_log, log_reading
from python_simulation.alert_system import send_alert_email

# ──────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Vehicle Tracker",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

HOME_LAT = 12.9141
HOME_LON = 77.6101

# ──────────────────────────────────────────────
# CUSTOM CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
    .stApp { background-color: #0d0d1a; color: #ffffff; }
    .main-title {
        font-size: 2.2rem; font-weight: bold;
        color: #00d4ff; text-align: center;
        padding: 10px; margin-bottom: 5px;
    }
    .subtitle {
        text-align: center; color: #888; font-size: 0.9rem;
        margin-bottom: 20px;
    }
    .metric-card {
        background: #1a1a2e; border-radius: 12px;
        padding: 15px; margin: 5px;
        border-left: 4px solid #00d4ff;
    }
    .alert-card {
        background: #2d0a0a; border-radius: 10px;
        padding: 10px; margin: 5px;
        border-left: 4px solid #ff4444;
        color: #ff8888;
    }
    .safe-card {
        background: #0a2d0a; border-radius: 10px;
        padding: 10px; margin: 5px;
        border-left: 4px solid #44ff44;
        color: #88ff88;
    }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# HEADER
# ──────────────────────────────────────────────
st.markdown(
    '<div class="main-title">🚗 IoT Vehicle Tracking & Theft Prevention</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Real-time GPS Monitoring | Geofence Detection | '
    'Theft Alerts</div>',
    unsafe_allow_html=True
)

# ──────────────────────────────────────────────
# SIDEBAR CONTROLS
# ──────────────────────────────────────────────
st.sidebar.title("⚙️ Control Panel")
scenario = st.sidebar.selectbox(
    "Select Scenario",
    ["parked", "normal", "geofence", "stolen"],
    index=1
)
auto_refresh = st.sidebar.checkbox("Auto Refresh (3s)", value=False)
readings_count = st.sidebar.slider("Readings to show", 10, 100, 30)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📍 Geofence Config")
geofence_radius = st.sidebar.slider("Radius (meters)", 100, 2000, 500)

st.sidebar.markdown("---")
st.sidebar.markdown("### ℹ️ System Info")
st.sidebar.info(
    "**Home Base**: ACS College Area, Bengaluru\n\n"
    "**Geofence**: 500m radius\n\n"
    "**Update Rate**: Every 2 seconds"
)

# ──────────────────────────────────────────────
# INITIALIZE SESSION STATE
# ──────────────────────────────────────────────
if "simulator" not in st.session_state:
    st.session_state.simulator = GPSSimulator()
    st.session_state.readings = []
    st.session_state.alert_log = []
    init_log()

# ──────────────────────────────────────────────
# GENERATE NEW READING
# ──────────────────────────────────────────────
col_btn1, col_btn2, col_btn3 = st.columns(3)

with col_btn1:
    if st.button("▶ Get Next Reading", use_container_width=True):
        st.session_state.simulator.set_scenario(scenario)
        reading = st.session_state.simulator.get_next_reading()
        st.session_state.readings.append(reading)
        log_reading(reading)
        send_alert_email(reading)

        if reading["alert"] != "NONE":
            st.session_state.alert_log.append(reading)

with col_btn2:
    if st.button("⚡ Run 10 Readings", use_container_width=True):
        st.session_state.simulator.set_scenario(scenario)
        for _ in range(10):
            reading = st.session_state.simulator.get_next_reading()
            st.session_state.readings.append(reading)
            log_reading(reading)
            if reading["alert"] != "NONE":
                st.session_state.alert_log.append(reading)

with col_btn3:
    if st.button("🗑 Clear Data", use_container_width=True):
        st.session_state.readings = []
        st.session_state.alert_log = []
        st.session_state.simulator = GPSSimulator()

# ──────────────────────────────────────────────
# METRICS ROW
# ──────────────────────────────────────────────
if st.session_state.readings:
    latest = st.session_state.readings[-1]

    m1, m2, m3, m4, m5 = st.columns(5)

    with m1:
        st.metric("📍 Latitude", latest["latitude"])
    with m2:
        st.metric("📍 Longitude", latest["longitude"])
    with m3:
        st.metric("⚡ Speed", f"{latest['speed_kmh']} km/h")
    with m4:
        st.metric("📏 From Home", f"{latest['distance_from_home_km']} km")
    with m5:
        geofence_status = "✅ Inside" if latest["inside_geofence"] else "🚨 Outside"
        st.metric("🔵 Geofence", geofence_status)

    # Alert Banner
    if latest["alert"] == "THEFT_ALERT":
        st.markdown(
            '<div class="alert-card">🚨 <b>THEFT ALERT ACTIVE!</b> '
            f'Vehicle detected at unusual speed/location. '
            f'<a href="{latest["google_maps_url"]}" target="_blank">'
            f'📍 Track Now</a></div>',
            unsafe_allow_html=True
        )
    elif latest["alert"] == "GEOFENCE_BREACH":
        st.markdown(
            '<div class="alert-card">⚠️ <b>GEOFENCE BREACH!</b> '
            'Vehicle has left the safe zone.</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div class="safe-card">✅ Vehicle status normal. '
            'All systems operational.</div>',
            unsafe_allow_html=True
        )

# ──────────────────────────────────────────────
# MAP + TABLE
# ──────────────────────────────────────────────
map_col, table_col = st.columns([3, 2])

with map_col:
    st.subheader("🗺️ Live Vehicle Map")
    m = folium.Map(
        location=[HOME_LAT, HOME_LON],
        zoom_start=15,
        tiles="CartoDB dark_matter"
    )

    # Geofence circle
    folium.Circle(
        [HOME_LAT, HOME_LON],
        radius=geofence_radius,
        color="#00d4ff",
        fill=True,
        fill_opacity=0.1,
        popup="Safe Zone"
    ).add_to(m)

    # Home marker
    folium.Marker(
        [HOME_LAT, HOME_LON],
        popup="🏠 Home Base",
        icon=folium.Icon(color="blue", icon="home")
    ).add_to(m)

    # Path + markers
    if st.session_state.readings:
        coords = [(r["latitude"], r["longitude"])
                  for r in st.session_state.readings]
        if len(coords) > 1:
            folium.PolyLine(
                coords, color="#00d4ff", weight=2
            ).add_to(m)

        for r in st.session_state.readings[-readings_count:]:
            color = "red" if r["alert"] != "NONE" else "green"
            folium.CircleMarker(
                [r["latitude"], r["longitude"]],
                radius=6,
                color=color,
                fill=True,
                popup=f"{r['timestamp']}<br>Alert: {r['alert']}"
            ).add_to(m)

    st_folium(m, width=700, height=450)

with table_col:
    st.subheader("📋 Recent Readings")
    if st.session_state.readings:
        df = pd.DataFrame(st.session_state.readings[-15:])
        display_cols = [
            "timestamp", "latitude", "longitude",
            "speed_kmh", "alert"
        ]
        st.dataframe(
            df[display_cols].style.applymap(
                lambda v: "background-color: #2d0a0a; color: #ff8888;"
                if v not in ["NONE", False] and isinstance(v, str)
                   and "ALERT" in v or "BREACH" in v else "",
                subset=["alert"]
            ),
            use_container_width=True,
            height=300
        )

    st.subheader("🚨 Alert Log")
    if st.session_state.alert_log:
        for alert in st.session_state.alert_log[-5:]:
            st.markdown(
                f'<div class="alert-card">'
                f'🔴 {alert["timestamp"]}<br>'
                f'<b>{alert["alert"]}</b> | Speed: {alert["speed_kmh"]} km/h'
                f'</div>',
                unsafe_allow_html=True
            )
    else:
        st.success("No alerts. Vehicle is safe.")

# ──────────────────────────────────────────────
# DOWNLOAD SECTION
# ──────────────────────────────────────────────
st.markdown("---")
dl_col1, dl_col2 = st.columns(2)

with dl_col1:
    if st.session_state.readings:
        df_download = pd.DataFrame(st.session_state.readings)
        csv_data = df_download.to_csv(index=False)
        st.download_button(
            "📥 Download CSV",
            data=csv_data,
            file_name="location_history.csv",
            mime="text/csv",
            use_container_width=True
        )

with dl_col2:
    log_file = "data/location_history.csv"
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            st.download_button(
                "📥 Download Full Log",
                data=f.read(),
                file_name="full_location_history.csv",
                mime="text/csv",
                use_container_width=True
            )

# Auto-refresh
if auto_refresh:
    time.sleep(3)
    st.rerun()