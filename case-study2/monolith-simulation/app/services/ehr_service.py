from ..database import SessionLocal
from ..models import MedicalRecord
from .user_service import get_user_by_id  # ⚠️ Same tight coupling pattern


def add_record(patient_id: int, doctor_id: int, diagnosis: str, prescription: str = None):
    db = SessionLocal()
    try:
        # Validasi langsung via import, bukan via API boundary
        patient = get_user_by_id(patient_id)
        if not patient:
            raise ValueError("Patient not found")

        record = MedicalRecord(patient_id=patient_id, doctor_id=doctor_id,
                               diagnosis=diagnosis, prescription=prescription)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    finally:
        db.close()


def get_record_by_id(record_id: int):
    db = SessionLocal()
    try:
        return db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    finally:
        db.close()


def list_records():
    db = SessionLocal()
    try:
        return db.query(MedicalRecord).all()
    finally:
        db.close()


def update_record(record_id: int, diagnosis: str = None, prescription: str = None):
    db = SessionLocal()
    try:
        rec = db.query(MedicalRecord).filter(
            MedicalRecord.id == record_id).first()
        if not rec:
            return None
        if diagnosis is not None:
            rec.diagnosis = diagnosis
        if prescription is not None:
            rec.prescription = prescription
        db.commit()
        db.refresh(rec)
        return rec
    finally:
        db.close()


def delete_record(record_id: int):
    db = SessionLocal()
    try:
        rec = db.query(MedicalRecord).filter(
            MedicalRecord.id == record_id).first()
        if not rec:
            return False
        db.delete(rec)
        db.commit()
        return True
    finally:
        db.close()
