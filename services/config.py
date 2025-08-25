import os
from dotenv import load_dotenv

load_dotenv()

CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))
COSINE_THRESHOLD = float(os.getenv("COSINE_THRESHOLD", "0.60"))
DOOR_OPEN_SECS = float(os.getenv("DOOR_OPEN_SECS", "2.5"))

