# PROJECT REPORT: Smart Face Recognition Attendance System

## 1. Abstract
Smart IoT-powered face-recognition attendance system using Flask + OpenCV/dlib + SQLite + ESP32/Arduino trigger flow.

## 2. Hardware
- ESP32/Arduino
- HC-SR04 ultrasonic sensor
- SSD1306 OLED

## 3. Software Flow
1. Sensor detects user
2. Edge client/bridge calls `/api/trigger-scan`
3. Backend verifies liveness + recognizes face
4. Attendance marked in SQLite
5. TTS + optional parent email notification

## 4. Main Modules
- `app.py`: Flask server, video stream, endpoints
- `face_recognition_module/recognizer.py`: liveness + recognition
- `database/db_handler.py`: DB operations
- `utils/notifier.py`: SMTP notifications
- `utils/tts_engine.py`: voice feedback

## 5. Security Notes
- Avoid hardcoded secrets
- Use environment variables for email credentials
- Add `.gitignore` for DB, dataset, and local files
