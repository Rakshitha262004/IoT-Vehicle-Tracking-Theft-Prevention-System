# 🚗 IoT Vehicle Tracking & Theft Prevention System

> Real-time GPS vehicle monitoring with geofence alerts, theft detection,
> cloud dashboard, and automated email alerts — built with ESP32 simulation,
> Python, ThingSpeak, and Streamlit.

---

## 📌 Problem Statement

Vehicle theft affects millions annually. Traditional security systems provide
no real-time location visibility. This project implements an IoT-based tracking
system that monitors vehicle location 24/7, detects unauthorized movement,
and sends instant alerts.

---

## 🏗️ Architecture

GPS Module → ESP32 → WiFi → ThingSpeak Cloud
↓                    ↓
Geofence Engine      Streamlit Dashboard
↓                    ↓
Alert System         Location History

---

## ⚙️ Components Used

| Component | Purpose |
|-----------|---------|
| ESP32 | WiFi microcontroller (simulated via Python) |
| NEO-6M GPS | Latitude/Longitude output (simulated) |
| ThingSpeak | IoT cloud dashboard |
| Streamlit | Web-based visualization |
| Folium | Interactive map rendering |
| FPDF | PDF report generation |
| smtplib | Email alert delivery |

---

## ✨ Features

- 🟢 Real-time GPS tracking (simulated with 4 scenarios)
- 📍 Google Maps URL generation for each reading
- 🔵 Haversine geofence detection (500m radius)
- 🚨 Theft detection (speed + location anomaly)
- 📧 Automated HTML email alerts
- ☁️ ThingSpeak cloud integration
- 📊 Streamlit live dashboard
- 🗺️ Folium interactive HTML map
- 📄 PDF + CSV report generation

---

## 🚀 Setup & Execution

### 1. Clone the repository
```bash
git clone https://github.com/Rakshitha262004/IoT-Vehicle-Tracking-Theft-Prevention-System.git
cd IoT-Vehicle-Tracking-Theft-Prevention-System
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env with your ThingSpeak API key and Gmail credentials
```

### 4. Run simulation
```bash
python main.py                          # All scenarios
python main.py --scenario stolen        # Theft scenario only
python main.py --scenario geofence      # Geofence breach only
```

### 5. Launch dashboard
```bash
streamlit run dashboard/app.py
```

---

## 📊 Sample Output

🟢 [01/30] 2025-06-10 14:23:01 | Lat: 12.91421 Lon: 77.61015 | Speed: 0.23 km/h | Alert: NONE
🔴 [15/30] 2025-06-10 14:23:31 | Lat: 12.9354 Lon: 77.6342 | Speed: 74.5 km/h | Alert: THEFT_ALERT
📍 Maps: https://www.google.com/maps?q=12.9354,77.6342

---
## Screenshots
![dashboard](outputs/1.png)
![dashboard](outputs/2.png)
![dashboard](outputs/3.png)

---
## Demo Video 
Link : https://drive.google.com/file/d/1ksKZdkxQRPNbWM8Z9ZVd8vXqhwSXK-84/view?usp=sharing

---

## 🔮 Future Improvements

- [ ] Real ESP32 + NEO-6M hardware integration
- [ ] SMS alerts via Twilio
- [ ] Mobile app with push notifications
- [ ] Speed limit enforcement alerts
- [ ] Route playback with timeline slider
- [ ] Multi-vehicle fleet monitoring

---

## 👨‍💻 Author

**Rakshitha A S** |  B.E. Cybersecurity  
GitHub: [@Rakshitha262004](https://github.com/Rakshitha262004)
