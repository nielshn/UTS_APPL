"""
FastAPI Entrypoint - FIXED VERSION
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional

from database import Base, engine, get_db
from models import Appointment, AppointmentStatus
from schemas import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from client import validate_user

# Initialize tables (development only - use Alembic for production)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MediTrack Appointment Service",
    version="1.0.0",
    description="Microservice untuk penjadwalan appointment pasien & dokter."
)

# Allow local frontend to call this service during development
app.add_middleware(
    CORSMiddleware,
    # Allow all origins during local development so the static frontend can call
    # these APIs without CORS errors. Restrict this in production.
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/v1/appointments/", response_model=AppointmentResponse,
          status_code=201)
async def create_appointment(data: AppointmentCreate, db: Session = Depends(get_db)):
    # Validasi patient & doctor existence via user-service
    await validate_user(data.patient_id)
    await validate_user(data.doctor_id)

    """Membuat appointment baru."""
    # TODO: Validasi patient_id & doctor_id via httpx.AsyncClient ke user-service
    db_appt = Appointment(**data.model_dump())
    db.add(db_appt)
    db.commit()
    db.refresh(db_appt)
    return db_appt


@app.get("/api/v1/appointments/", response_model=List[AppointmentResponse])
def list_appointments(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    patient_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Appointment)
    if patient_id:
        query = query.filter(Appointment.patient_id == patient_id)
    return query.offset(skip).limit(limit).all()


@app.get("/api/v1/appointments/{appt_id}", response_model=AppointmentResponse)
def get_appointment(appt_id: int, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appt


@app.patch("/api/v1/appointments/{appt_id}", response_model=AppointmentResponse)
def update_appointment(appt_id: int, data: AppointmentUpdate, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(appt, key, value)

    db.commit()
    db.refresh(appt)
    return appt


@app.delete("/api/v1/appointments/{appt_id}", status_code=204)
def delete_appointment(appt_id: int, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    db.delete(appt)
    db.commit()
    return JSONResponse(status_code=204, content=None)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "appointment-service"}
