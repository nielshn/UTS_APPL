"""
SQLAlchemy ORM Entities.
Dalam microservices, hindari Foreign Key ke layanan lain.
Gunakan string/UUID sebagai referensi lintas bounded context.
"""

from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, DateTime, Enum as SAEnum, Integer
from database import Base


class AppointmentStatus(str, PyEnum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


class Appointment(Base):
    __tablename__ = "appointments"

    # Use Integer primary key so autoincrement works with SQLite/SQLAlchemy
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # patient_id/doctor_id are integer IDs referencing the user service
    patient_id = Column(Integer, nullable=False, index=True,
                        comment="Referensi ke User Service")
    doctor_id = Column(Integer, index=True,
                       comment="Referensi ke User Service")

    # Use 'scheduled_at' to match the Pydantic schema field name
    scheduled_at = Column(DateTime, nullable=False,
                          comment="ISO 8601 datetime")
    status = Column(SAEnum(AppointmentStatus),
                    default=AppointmentStatus.SCHEDULED)
    notes = Column(String(500), nullable=True,
                   comment="Catatan tambahan untuk janji temu")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)

    def __repr__(self):
        return (
            f"<Appointment {self.id}, patient_id={self.patient_id}, "
            f"doctor_id={self.doctor_id}, scheduled_at={self.scheduled_at}, "
            f"status={self.status}>"
        )
