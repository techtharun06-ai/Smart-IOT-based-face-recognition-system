from flask import Flask, render_template, request, jsonify
from datetime import datetime
import os
import cv2

from flask import Response
import threading

# Import custom modules
from config import BASE_DIR
import pandas as pd
from utils.tts_engine import speak
from database.db_handler import init_db, mark_attendance, get_daily_attendance, get_absentees_for_date, get_student_by_id, get_unique_present_count, get_db_connection
from utils.notifier import send_absence_email
from face_recognition_module.recognizer import check_liveness_and_recognize
app = Flask(__name__)

# Initialize the db on startup
init_db()

# Global Camera Object and Threading Lock for safe concurrency
# Use CAP_DSHOW to prevent Windows MSMF backend crashes
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
camera_lock = threading.Lock()
latest_frame = None
latest_scan_info = None

def capture_loop():
    """Aggressively reads the camera but yields to the OS to prevent MSMF buffer corruption."""
    global latest_frame
    import time
    while True:
        success, frame = camera.read()
        if success:
            with camera_lock:
                latest_frame = frame.copy()
        time.sleep(0.01) # 10ms rest to prevent driver burnout

# Start the background camera thread immediately
threading.Thread(target=capture_loop, daemon=True).start()

def gen_frames():
    """Generator function to continuously yield video frames as MJPEG."""
    global latest_frame
    import time
    while True:
        time.sleep(0.03) # Cap HTML streaming at ~30 FPS and force Python to yield to the camera thread!

        with camera_lock:
            if latest_frame is None:
                continue
            frame = latest_frame.copy()

        # Mirror picture for natural view
        frame = cv2.flip(frame, 1)

        # --- NEW: Draw AI Visual HUD ---
        global latest_scan_info
        if latest_scan_info is not None:
            box, name, scan_time = latest_scan_info

            # Draw persistent top-level banner if we are currently verifying
            if name == "PLEASE BLINK - VERIFYING...":
                cv2.putText(frame, name, (50, 50), cv2.FONT_HERSHEY_DUPLEX, 1.0, (0, 165, 255), 2)
            # Keep the green bounding box physically rendered on the video feed for 3.5 seconds
            if time.time() - scan_time < 3.5 and box is not None:
                top, right, bottom, left = box

                # Because the image is physically mirrored, we must invert the rectangle coordinates relative to the width
                height, width, _ = frame.shape
                l_flip = width - right
                r_flip = width - left

                # 1. Bounding Box
                cv2.rectangle(frame, (l_flip, top), (r_flip, bottom), (0, 255, 0), 2)
                # 2. Name Tag Background
                cv2.rectangle(frame, (l_flip, bottom - 35), (r_flip, bottom), (0, 255, 0), cv2.FILLED)
                # 3. Floating Text
                cv2.putText(frame, name, (l_flip + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)

        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue

        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/')
def dashboard():
    today_str = datetime.now().strftime('%Y-%m-%d')
    records = get_daily_attendance(today_str)
    absentees = get_absentees_for_date(today_str)
    unique_present = get_unique_present_count(today_str)

    # Format for display
    return render_template('index.html', date=today_str, attendance=records, absentees=absentees, unique_present=unique_present)

@app.route('/api/students/absent', methods=['GET'])
def get_absentees():
    today_str = datetime.now().strftime('%Y-%m-%d')
    absentees = get_absentees_for_date(today_str)
    return jsonify(absentees)

@app.route('/notify/<student_id>', methods=['POST'])
def notify_parent_manual(student_id):
    student = get_student_by_id(student_id)
    if student:
        # Calculate real absent hours for today
        today_str = datetime.now().strftime('%Y-%m-%d')
        conn = get_db_connection()
        count = conn.execute('SELECT COUNT(*) FROM attendance WHERE student_id = ? AND date = ?', (student_id, today_str)).fetchone()[0]
        conn.close()

        from config import TOTAL_CLASS_HOURS
        real_absent = TOTAL_CLASS_HOURS - count
        if real_absent < 0:
            real_absent = 0

        # Send physical email with real absent hours
        success = send_absence_email(student['parent_email'], student['name'], real_absent)
        if success:
            return jsonify({"status": "success", "message": f"Email successfully sent to {student['parent_email']}!"}), 200
        else:
            return jsonify({"status": "error", "message": "SMTP Failed. Check terminal for Google Auth error."}), 500
    return jsonify({"status": "error", "message": "Student not found in database."}), 404

@app.route('/api/export-attendance')
def export_attendance():
    """Generates an instantaneous CSV Excel report download using Pandas."""
    from config import TOTAL_CLASS_HOURS
    conn = get_db_connection()
    query = f"""
        SELECT
            s.name as "Student Name",
            a.date as "Date",
            COUNT(a.id) as "Classes Attended",
            ({TOTAL_CLASS_HOURS} - COUNT(a.id)) as "Missed Classes"
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        GROUP BY s.id, a.date
        ORDER BY s.name ASC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    csv_str = df.to_csv(index=False)
    return Response(
        csv_str,
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=Smart_Attendance_Report.csv"}
    )

@app.route('/api/trigger-scan', methods=['GET', 'POST'])
def trigger_scan():
    """
    This endpoint is called by the ESP32 when the ultrasonic sensor detects someone.
    It activates the webcam, runs recognition, marks attendance, checks absentees and triggers email.
    """
    now = datetime.now()
    today_str = now.strftime('%Y-%m-%d')
    time_str = now.strftime('%H:%M:%S')

    # RAPID DEMO MODE: Instead of full Hour blocks, divide the current minute by 2
    two_min_window = now.minute // 2
    hour_block = f"{today_str}-{now.strftime('%H')}-m{two_min_window}"

    # Run recognition using Liveness Generator
    global latest_frame, latest_scan_info
    import time

    def frame_generator():
        from config import LIVENESS_TIMEOUT
        start = time.time()
        while time.time() - start < LIVENESS_TIMEOUT + 0.5:
            with camera_lock:
                f = latest_frame.copy() if latest_frame is not None else None

            # Send UI hint to the frontend
            latest_scan_info = (None, "PLEASE BLINK - VERIFYING...", time.time())
            yield f
            time.sleep(0.05)

    result, out_frame, box = check_liveness_and_recognize(frame_generator())

    if result.get('status') == 'error':
        speak(result.get('message', 'Access Denied'))
        return jsonify({"status": "error", "message": result.get('message', 'Unknown Person')}), 404

    student_id = result['id']
    # Cache the scan so the Video Stream thread can actively draw the Tracker Box HUD
    latest_scan_info = (box, student_id, time.time())

    # Mark in Database
    success = mark_attendance(student_id, today_str, time_str, hour_block)

    if success:
        speak(f"Welcome {student_id}, attendance logged")
        return jsonify({"status": "success", "message": f"Welcome {student_id}"}), 200
    else:
        speak(f"{student_id}, you are already marked")
        return jsonify({"status": "info", "message": f"Already Marked: {student_id}"}), 200

if __name__ == '__main__':
    # Make accessible on the local network so the ESP32 can reach it
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
