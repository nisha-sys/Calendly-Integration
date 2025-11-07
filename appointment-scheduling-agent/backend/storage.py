import json
from pathlib import Path
from typing import List, Dict

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
BOOKINGS_FILE = DATA_DIR / "bookings.json"
SCHEDULE_FILE = DATA_DIR / "doctor_schedule.json"

def load_existing_bookings() -> List[Dict]:
    if BOOKINGS_FILE.exists():
        try:
            return json.loads(BOOKINGS_FILE.read_text())
        except Exception:
            return []
    return []

def save_bookings(bookings: List[Dict]):
    try:
        BOOKINGS_FILE.write_text(json.dumps(bookings, indent=2))
    except Exception:
        pass

def load_schedule():
    if SCHEDULE_FILE.exists():
        return json.loads(SCHEDULE_FILE.read_text())
    return {
        "working_hours": {"start": "09:00", "end": "17:00", "slot_granularity_min": 15},
        "existing_appointments": []
    }
