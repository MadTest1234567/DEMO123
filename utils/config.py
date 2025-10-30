import os
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

BROWSER = os.getenv("BROWSER", "chromium").lower()
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
RESOLUTION = os.getenv("RESOLUTION", "1920x1080")
STEP_SCREENSHOTS = os.getenv("STEP_SCREENSHOTS", "false").lower() == "true"

def get_resolution():
    try:
        width, height = map(int, RESOLUTION.split("x"))
    except Exception:
        width, height = 1920, 1080
    return width, height

# Add more config variables as needed