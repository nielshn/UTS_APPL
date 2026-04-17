"""Appointment Service: REST Validation + Event Placeholder"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from database import Base, engine, get_db
from fastapi.middleware.cors import CORSMiddleware  # ✅ Tambah import ini
from models import Appointment
from schemas import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from client import validate_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack Appointment Service (Transformed)")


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


@app.post("/api/v1/appointments/", response_model=AppointmentResponse, status_code=201)
async def create_appointment(data: AppointmentCreate, db: Session = Depends(get_db)):
    # 🔀 LOOSE COUPLING: validate user ids via client
    await validate_user(data.patient_id)
    await validate_user(data.doctor_id)

    appt = Appointment(**data.model_dump())
    db.add(appt)
    db.commit()
    db.refresh(appt)

    # 🔀 MESSAGE QUEUE CONCEPT (Rubrik: Show how communication changes)
    print(
        f"[EVENT] Publishing AppointmentBooked -> patient:{appt.patient_id} doc:{appt.doctor_id}")
    return appt


@app.get("/api/v1/appointments/", response_model=List[AppointmentResponse])
def list_appointments(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Appointment).offset(skip).limit(limit).all()


@app.get("/api/v1/appointments/{appt_id}", response_model=AppointmentResponse)
def get_appointment(appt_id: int, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(404, "Appointment not found")
    return appt


@app.patch("/api/v1/appointments/{appt_id}", response_model=AppointmentResponse)
def update_appointment(appt_id: int, data: AppointmentUpdate, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(404, "Appointment not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(appt, k, v)
    db.commit()
    db.refresh(appt)
    return appt


@app.delete("/api/v1/appointments/{appt_id}", status_code=204)
def delete_appointment(appt_id: int, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(404, "Appointment not found")
    db.delete(appt)
    db.commit()
