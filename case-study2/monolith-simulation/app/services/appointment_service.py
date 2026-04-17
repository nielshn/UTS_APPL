# 🔴 DIRECT IMPORT & SHARED DB (TIGHT COUPLING DEMONSTRATION)
from ..database import SessionLocal
from ..models import Appointment
from .user_service import get_user_by_id  # ⚠️ Direct in-process call
from datetime import datetime


def book_appointment(patient_id: int, doctor_id: int, scheduled_at: str):
    db = SessionLocal()
    try:
        # Tight coupling: memanggil fungsi lain dalam thread/process yang sama
        doctor = get_user_by_id(doctor_id)
        if not doctor or doctor.role != "doctor":
            raise ValueError("Invalid doctor ID or user not found")

        # accept ISO datetime strings as well as datetime objects
        if isinstance(scheduled_at, str):
            try:
                scheduled_at = datetime.fromisoformat(scheduled_at)
            except Exception:
                raise ValueError("scheduled_at must be an ISO datetime string")

        appt = Appointment(
            patient_id=patient_id, doctor_id=doctor_id, scheduled_at=scheduled_at
        )
        db.add(appt)
        db.commit()
        db.refresh(appt)
        return {"status": "booked", "id": appt.id}
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_appointment_by_id(appt_id: int):
    db = SessionLocal()
    try:
        return db.query(Appointment).filter(Appointment.id == appt_id).first()
    finally:
        db.close()


def list_appointments():
    db = SessionLocal()
    try:
        return db.query(Appointment).all()
    finally:
        db.close()


def update_appointment(appt_id: int, scheduled_at: str = None, status: str = None):
    db = SessionLocal()
    try:
        appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
        if not appt:
            return None
        if scheduled_at is not None:
            if isinstance(scheduled_at, str):
                try:
                    scheduled_at = datetime.fromisoformat(scheduled_at)
                except Exception:
                    raise ValueError(
                        "scheduled_at must be an ISO datetime string")
            appt.scheduled_at = scheduled_at
        if status is not None:
            appt.status = status
        db.commit()
        db.refresh(appt)
        return appt
    finally:
        db.close()


def delete_appointment(appt_id: int):
    db = SessionLocal()
    try:
        appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
        if not appt:
            return False
        db.delete(appt)
        db.commit()
        return True
    finally:
        db.close()
