# Appointment Scheduling Agent (Mock Calendly)

Implements GET /api/calendly/availability and POST /api/calendly/book using FastAPI.

## Setup

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Then open http://127.0.0.1:8000/docs

## Example

GET /api/calendly/availability?date=2025-11-07&appointment_type=consultation

POST /api/calendly/book
{
  "appointment_type":"consultation",
  "date":"2025-11-07",
  "start_time":"11:00",
  "patient":{"name":"John Doe","email":"john@example.com","phone":"+91-9000000000"},
  "reason":"Annual checkup"
}
