# 🎯 Smart Face Recognition Attendance System

> A fully automated, IoT-integrated attendance management system powered by real-time face recognition with anti-spoofing liveness detection.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-IoT-E7352C?style=for-the-badge&logo=espressif&logoColor=white)

---

## 📖 About

**Smart Face Attendance** combines a Python/Flask backend, an OpenCV + dlib computer vision pipeline, an ESP32 IoT edge device with ultrasonic proximity sensing, and a glassmorphism web dashboard — all working together as a seamless end-to-end solution for automated attendance tracking.

The system captures facial data, trains a lightweight recognition model using 128-dimensional dlib face encodings, and verifies identity in real time through a liveness check (blink detection) to prevent photo/video spoofing. When an ESP32 ultrasonic sensor detects a person nearby, it triggers the Flask server over WiFi, which activates the webcam, runs the recognition pipeline, logs attendance in an SQLite database, and updates the live dashboard — all within seconds.

---

## ✨ Key Features

| Feature | Description |
|:---|:---|
| 🧠 **Face Recognition** | Uses dlib 128-dimensional face encodings to identify registered students from a live webcam feed with configurable tolerance |
| 👁️ **Liveness / Anti-Spoofing** | Eye Aspect Ratio (EAR)–based blink detection prevents photo/video spoofing |
| 📡 **IoT Edge Trigger** | ESP32 + HC-SR04 trigger scans automatically when someone is detected nearby |
| 🎥 **Real-Time Video HUD** | Live MJPEG stream with AI visual overlay: boxes, tags, verification banner |
| 📧 **Automated Absentee Alerts** | SMTP email notifications to parents/guardians |
| 🔊 **Text-to-Speech Feedback** | Audible voice announcements for recognition events |
| 📊 **Attendance Reporting** | One-click CSV export of attendance data via Pandas |
| 💎 **Dashboard** | Flask UI with attendance metrics, absentees, and controls |

---

## 🏗️ Architecture

```
ESP32/Arduino Sensor -> Flask /api/trigger-scan -> Recognition + Liveness -> SQLite + TTS + Email -> Dashboard
```

---

## 📸 Screenshots (Template)

> Add your screenshots to `docs/images/` and update paths below.

### Dashboard
![Dashboard Screenshot](docs/images/dashboard.png)

### Live Recognition HUD
![Recognition HUD](docs/images/live-hud.png)

### Attendance Report Export
![Report Export](docs/images/report-export.png)

---

## 🛠️ Tech Stack

- Python 3.9+
- Flask
- OpenCV + dlib + face_recognition
- SQLite3
- ESP32 / Arduino + HC-SR04 + SSD1306
- Pandas

---

## 🚀 Getting Started

```bash
pip install -r requirements.txt
python app.py
```

Open: `http://localhost:5000`

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|:---|:---|:---|
| GET | `/` | Dashboard |
| GET | `/video_feed` | Live MJPEG stream |
| GET/POST | `/api/trigger-scan` | Trigger recognition |
| GET | `/api/students/absent` | Absentees JSON |
| POST | `/notify/<student_id>` | Send parent email |
| GET | `/api/export-attendance` | Download CSV |

---

## 🔐 Environment Variables

Create `.env` (or set in shell):

- `SENDER_EMAIL`
- `SENDER_PASSWORD`

---

## 📜 License

For educational and research purposes.
