from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict

class AvailabilityQuery(BaseModel):
    date: str  # YYYY-MM-DD
    appointment_type: str

class Patient(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None

class BookingRequest(BaseModel):
    appointment_type: str
    date: str  # YYYY-MM-DD
    start_time: str  # "HH:MM"
    patient: Patient
    reason: Optional[str] = None

class Slot(BaseModel):
    start_time: str
    end_time: str
    available: bool
