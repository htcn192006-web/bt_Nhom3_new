import os
from dotenv import load_dotenv

load_dotenv()


BASE_URL = os.getenv(
    "BASE_URL",
    "http://127.0.0.1:8000"
)

BASE_URL = BASE_URL.rstrip("/")

LOGIN_URL = f"{BASE_URL}/login"
CERTIFICATE_URL = f"{BASE_URL}/certificates"

DASHBOARD_URL = f"{BASE_URL}/dashboard"

HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"

TIMEOUT = int(os.getenv("TIMEOUT", "10"))

STUDENT_USERNAME = os.getenv("STUDENT_USERNAME", "")

STUDENT_PASSWORD = os.getenv("STUDENT_PASSWORD", "")
STUDENT_EMAIL = os.getenv("STUDENT_EMAIL", "")

SECOND_STUDENT_USERNAME = os.getenv(
    "SECOND_STUDENT_USERNAME",
    ""
)

SECOND_STUDENT_PASSWORD = os.getenv(
    "SECOND_STUDENT_PASSWORD",
    ""
)

SECOND_STUDENT_EMAIL = os.getenv(
    "SECOND_STUDENT_EMAIL",
    ""
)

THIRD_STUDENT_USERNAME = os.getenv("THIRD_STUDENT_USERNAME", "")
THIRD_STUDENT_PASSWORD = os.getenv("THIRD_STUDENT_PASSWORD", "")
THIRD_STUDENT_EMAIL = os.getenv("THIRD_STUDENT_EMAIL", "")

STAFF_USERNAME = os.getenv("STAFF_USERNAME", "")
STAFF_PASSWORD = os.getenv("STAFF_PASSWORD", "")