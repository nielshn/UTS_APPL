"""
Appointment Service Entities
References patient_id & doctor_id as plain integers (validated via HTTP, not DB FK)
"""
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, Integer, String, DateTime, Enum as SAEnum
from database import Base


class AppointmentStatus(str, PyEnum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, nullable=False, index=True,
                        comment="Ref: user-service")
    doctor_id = Column(Integer, nullable=False, index=True,
                       comment="Ref: user-service")
    scheduled_at = Column(DateTime, nullable=False)
    status = Column(SAEnum(AppointmentStatus),
                    default=AppointmentStatus.SCHEDULED)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)
