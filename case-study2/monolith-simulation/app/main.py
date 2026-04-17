# SINGLE ENTRYPOINT (MONOLITH)
from fastapi import FastAPI, HTTPException, Depends, Body
from typing import Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .services.appointment_service import (
    book_appointment,
    get_appointment_by_id,
    list_appointments,
    update_appointment,
    delete_appointment,
)
from .services.ehr_service import (
    add_record,
    get_record_by_id,
    list_records,
    update_record,
    delete_record,
)
from .services.user_service import (
    create_user,
    get_all_users,
    get_user_by_id,
    update_user,
    delete_user,
)

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack Monolith Simulation")


class UserCreate(BaseModel):
    name: str
    email: str
    role: str

    class Config:
        extra = "ignore"  # tolerate additional fields like password_hash in requests


@app.post("/users", status_code=201)
def register(
    name: Optional[str] = None,
    email: Optional[str] = None,
    role: Optional[str] = None,
    user: Optional[UserCreate] = Body(None),
):
    """Create a user.

    Supports both query params (legacy) and JSON body. JSON body takes precedence.
    """
    if user is not None:
        name = user.name
        email = user.email
        role = user.role

    if not (name and email and role):
        raise HTTPException(
            status_code=400, detail="name, email and role are required")

    return create_user(name, email, role)


@app.post("/appointments", status_code=201)
def book(
    patient_id: Optional[int] = None,
    doctor_id: Optional[int] = None,
    scheduled_at: Optional[str] = None,
    appt: Optional[dict] = Body(None),
):
    """Book appointment using query params (legacy) or JSON body (preferred).

    JSON body example: {"patient_id":1, "doctor_id":2, "scheduled_at":"2023-01-01T09:00:00"}
    """
    if appt is not None:
        patient_id = appt.get("patient_id")
        doctor_id = appt.get("doctor_id")
        scheduled_at = appt.get("scheduled_at")

    if not (patient_id and doctor_id and scheduled_at):
        raise HTTPException(
            status_code=400, detail="patient_id, doctor_id and scheduled_at are required")

    try:
        return book_appointment(patient_id, doctor_id, scheduled_at)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/records", status_code=201)
def add_ehr(
    patient_id: Optional[int] = None,
    doctor_id: Optional[int] = None,
    diagnosis: Optional[str] = None,
    prescription: Optional[str] = None,
    record: Optional[dict] = Body(None),
):
    """Add medical record via query params or JSON body."""
    if record is not None:
        patient_id = record.get("patient_id")
        doctor_id = record.get("doctor_id")
        diagnosis = record.get("diagnosis")
        prescription = record.get("prescription")

    if not (patient_id and doctor_id and diagnosis):
        raise HTTPException(
            status_code=400, detail="patient_id, doctor_id and diagnosis are required")

    try:
        return add_record(patient_id, doctor_id, diagnosis, prescription)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# User CRUD endpoints


@app.get("/users")
def users_list():
    return get_all_users()


@app.get("/users/{user_id}")
def user_get(user_id: int):
    u = get_user_by_id(user_id)
    if not u:
        raise HTTPException(status_code=404, detail="user not found")
    return u


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None


@app.put("/users/{user_id}")
def user_update(user_id: int, payload: UserUpdate):
    u = update_user(user_id, name=payload.name,
                    email=payload.email, role=payload.role)
    if not u:
        raise HTTPException(status_code=404, detail="user not found")
    return u


@app.delete("/users/{user_id}", status_code=204)
def user_delete(user_id: int):
    ok = delete_user(user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="user not found")
    return {}


# Appointment CRUD


@app.get("/appointments")
def appointments_list():
    return list_appointments()


@app.get("/appointments/{appt_id}")
def appointment_get(appt_id: int):
    a = get_appointment_by_id(appt_id)
    if not a:
        raise HTTPException(status_code=404, detail="appointment not found")
    return a


class AppointmentUpdate(BaseModel):
    scheduled_at: Optional[str] = None
    status: Optional[str] = None


@app.put("/appointments/{appt_id}")
def appointment_update(appt_id: int, payload: AppointmentUpdate):
    try:
        a = update_appointment(
            appt_id, scheduled_at=payload.scheduled_at, status=payload.status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not a:
        raise HTTPException(status_code=404, detail="appointment not found")
    return a


@app.delete("/appointments/{appt_id}", status_code=204)
def appointment_delete(appt_id: int):
    ok = delete_appointment(appt_id)
    if not ok:
        raise HTTPException(status_code=404, detail="appointment not found")
    return {}


# Medical Record CRUD


@app.get("/records")
def records_list():
    return list_records()


@app.get("/records/{record_id}")
def record_get(record_id: int):
    r = get_record_by_id(record_id)
    if not r:
        raise HTTPException(status_code=404, detail="record not found")
    return r


class RecordUpdate(BaseModel):
    diagnosis: Optional[str] = None
    prescription: Optional[str] = None


@app.put("/records/{record_id}")
def record_update(record_id: int, payload: RecordUpdate):
    r = update_record(record_id, diagnosis=payload.diagnosis,
                      prescription=payload.prescription)
    if not r:
        raise HTTPException(status_code=404, detail="record not found")
    return r


@app.delete("/records/{record_id}", status_code=204)
def record_delete(record_id: int):
    ok = delete_record(record_id)
    if not ok:
        raise HTTPException(status_code=404, detail="record not found")
    return {}
