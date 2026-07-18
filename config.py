import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database Config
DB_PATH = os.path.join(BASE_DIR, 'database', 'attendance.db')

# Face Recognition Settings
DATASET_DIR = os.path.join(BASE_DIR, 'dataset')
MODEL_PATH = os.path.join(BASE_DIR, 'face_recognition_module', 'face_encodings.pkl')

MAX_IMAGES_PER_STUDENT = 50

# Notification Config
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
# Use environment variables for credentials (do NOT hardcode secrets)
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "your_email@gmail.com")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD")

# Attendance Logic
TOTAL_CLASS_HOURS = 4
MAX_ABSENT_HOURS = 2

# Liveness Detection (Anti-Spoofing)
EAR_THRESHOLD = 0.25      # Eye Aspect Ratio threshold (below this is considered closed)
EAR_CONSEC_FRAMES = 2     # Number of consecutive frames eye must be closed to count as a blink
LIVENESS_TIMEOUT = 3.0    # Seconds to wait for a blink before failing proxy check
