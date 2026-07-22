import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = os.getenv("INPUT_FILE")
OUTPUT_FOLDER = os.getenv("OUTPUT_FOLDER", os.path.join(BASE_DIR, "data", "output"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "50000"))
