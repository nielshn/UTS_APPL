from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from database import Base, engine, get_db
from fastapi.middleware.cors import CORSMiddleware
from models import MedicalRecord
from schemas import EHRCreate, EHRUpdate, EHRResponse

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack EHR Service", version="1.0.0")

# Allow frontend during local development
app.add_middleware(
    CORSMiddleware,
    # Allow all origins during local development so the frontend can call
    # the EHR APIs. Restrict in production to your front-end domain.
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/v1/records/", response_model=EHRResponse, status_code=201)
def create_record(data: EHRCreate, db: Session = Depends(get_db)):
    # TODO: Validasi existence patient_id & doctor_id via httpx.AsyncClient ke user-service
    record = MedicalRecord(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/api/v1/records/", response_model=List[EHRResponse])
def list_records(patient_id: int = Query(None), skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    q = db.query(MedicalRecord)
    if patient_id:
        q = q.filter(MedicalRecord.patient_id == patient_id)
    return q.offset(skip).limit(limit).all()


@app.get("/api/v1/records/{record_id}", response_model=EHRResponse)
def get_record(record_id: int, db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not rec:
        raise HTTPException(404, "Record not found")
    return rec


@app.patch("/api/v1/records/{record_id}", response_model=EHRResponse)
def update_record(record_id: int, data: EHRUpdate, db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not rec:
        raise HTTPException(404, "Record not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(rec, k, v)
    db.commit()
    db.refresh(rec)
    return rec


@app.delete("/api/v1/records/{record_id}", status_code=204)
def delete_record(record_id: int, db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not rec:
        raise HTTPException(404, "Record not found")
    db.delete(rec)
    db.commit()
