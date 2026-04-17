"""EHR Service: Independent DB + Cross-Service Validation"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware  # ✅ Tambah import ini
from database import Base, engine, get_db
from models import MedicalRecord
from schemas import EHRCreate, EHRUpdate, EHRResponse
from client import validate_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack EHR Service (Transformed)")

# ✅ CORS CONFIGURATION - Tambah ini setelah app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",  # Frontend port (sesuaikan)
        "http://localhost:8090",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:8090",
        "*",  # ⚠️ Hapus di production! Hanya untuk development
    ],
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, PUT, PATCH, DELETE
    allow_headers=["*"],  # Content-Type, Authorization, dll
)


@app.post("/api/v1/records/", response_model=EHRResponse, status_code=201)
async def create_record(data: EHRCreate, db: Session = Depends(get_db)):
    await validate_user(data.patient_id)
    await validate_user(data.doctor_id)

    record = MedicalRecord(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/api/v1/records/", response_model=List[EHRResponse])
def list_records(skip: int = 0, limit: int = 50, patient_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(MedicalRecord)
    if patient_id:
        q = q.filter(MedicalRecord.patient_id == patient_id)
    return q.offset(skip).limit(limit).all()


@app.get("/api/v1/records/{record_id}", response_model=EHRResponse)
def get_record(record_id: int, db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not rec:
        raise HTTPException(404, "Medical record not found")
    return rec


@app.patch("/api/v1/records/{record_id}", response_model=EHRResponse)
def update_record(record_id: int, data: EHRUpdate, db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not rec:
        raise HTTPException(404, "Medical record not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(rec, k, v)
    db.commit()
    db.refresh(rec)
    return rec


@app.delete("/api/v1/records/{record_id}", status_code=204)
def delete_record(record_id: int, db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not rec:
        raise HTTPException(404, "Medical record not found")
    db.delete(rec)
    db.commit()
