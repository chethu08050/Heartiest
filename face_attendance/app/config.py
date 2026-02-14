from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./face_attendance.db")

# Security Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here-make-it-long-and-random")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# Face Recognition Configuration
FACE_CONFIDENCE_THRESHOLD = float(os.getenv("FACE_CONFIDENCE_THRESHOLD", "0.6"))
BLINK_THRESHOLD = float(os.getenv("BLINK_THRESHOLD", "0.25"))

# Webcam Configuration
WEBCAM_INDEX = int(os.getenv("WEBCAM_INDEX", "0"))

# Admin Credentials (In production, store these securely)
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")