from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta, time
from typing import List
from .models import AvailabilityQuery, BookingRequest, Slot
from . import storage
import random
import string

app = FastAPI(title="Mock Calendly - Appointment Scheduling API")

APPOINTMENT_TYPES = {
    "consultation": 30,
    "followup": 15,
    "physical": 45,
    "specialist": 60
}

BOOKINGS = storage.load_existing_bookings()
SCHEDULE = storage.load_schedule()
WORK_START = SCHEDULE.get("working_hours", {}).get("start", "09:00")
WORK_END = SCHEDULE.get("working_hours", {}).get("end", "17:00")
GRANULARITY = SCHEDULE.get("working_hours", {}).get("slot_granularity_min", 15)

def parse_time(t: str):
    return datetime.strptime(t, "%H:%M").time()

def make_slot_strings(start_dt, duration_min):
    end_dt = start_dt + timedelta(minutes=duration_min)
    return start_dt.strftime("%H:%M"), end_dt.strftime("%H:%M")

def generate_time_slots(date_str: str, duration_min: int) -> List[Slot]:
    date = datetime.strptime(date_str, "%Y-%m-%d").date()
    start_time = parse_time(WORK_START)
    end_time = parse_time(WORK_END)
    start_dt = datetime.combine(date, start_time)
    end_dt = datetime.combine(date, end_time)

    slots = []
    current = start_dt
    while current + timedelta(minutes=duration_min) <= end_dt:
        s, e = make_slot_strings(current, duration_min)
        slots.append(Slot(start_time=s, end_time=e, available=True))
        current += timedelta(minutes=GRANULARITY)
    return slots

def bookings_for_date(date: str):
    return [b for b in BOOKINGS if b.get("date") == date]

def is_conflict(date: str, start_time: str, duration_min: int):
    r_start = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
    r_end = r_start + timedelta(minutes=duration_min)
    for b in bookings_for_date(date):
        b_start = datetime.strptime(f"{b['date']} {b['start_time']}", "%Y-%m-%d %H:%M")
        b_end = b_start + timedelta(minutes=b["duration_min"])
        if r_start < b_end and b_start < r_end:
            return True
    return False

def generate_booking_id(date: str):
    ymd = date.replace("-", "")
    return f"APPT-{ymd}-{random.randint(100,999)}"

def generate_confirmation_code(length=6):
    import string
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

@app.get("/api/calendly/availability")
def get_availability(date: str = Query(...), appointment_type: str = Query(...)):
    appt_type_key = appointment_type.lower()
    if appt_type_key not in APPOINTMENT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid appointment type")

    try:
        _ = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")

    duration = APPOINTMENT_TYPES[appt_type_key]
    all_slots = generate_time_slots(date, duration)

    for slot in all_slots:
        if is_conflict(date, slot.start_time, duration):
            slot.available = False

    available_slots = [s for s in all_slots if s.available]
    response = {
        "date": date,
        "appointment_type": appt_type_key,
        "available_slots": [s.dict() for s in all_slots]
    }
    if not available_slots:
        response["message"] = "No availability"
    return JSONResponse(response)

@app.post("/api/calendly/book")
def book_appointment(payload: BookingRequest):
    appt_type_key = payload.appointment_type.lower()
    if appt_type_key not in APPOINTMENT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid appointment type")

    try:
        _ = datetime.strptime(payload.date, "%Y-%m-%d").date()
        _ = datetime.strptime(payload.start_time, "%H:%M").time()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date/time format")

    duration = APPOINTMENT_TYPES[appt_type_key]
    if is_conflict(payload.date, payload.start_time, duration):
        raise HTTPException(status_code=409, detail="Slot already booked")

    booking_id = generate_booking_id(payload.date)
    confirmation = generate_confirmation_code()
    booking = {
        "booking_id": booking_id,
        "status": "confirmed",
        "confirmation_code": confirmation,
        "details": payload.dict()
    }
    BOOKINGS.append({
        "date": payload.date,
        "start_time": payload.start_time,
        "appointment_type": appt_type_key,
        "duration_min": duration,
        "patient": payload.patient.dict(),
        "reason": payload.reason,
        "booking_id": booking_id
    })
    storage.save_bookings(BOOKINGS)
    return JSONResponse(booking)
