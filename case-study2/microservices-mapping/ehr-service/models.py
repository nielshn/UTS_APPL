"""
EHR Service Entities
Clinical data isolated from scheduling & user domains
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from database import Base


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, nullable=False, index=True,
                        comment="Ref: user-service")
    doctor_id = Column(Integer, nullable=False, index=True,
                       comment="Ref: user-service")
    diagnosis = Column(Text, nullable=False)
    prescription = Column(Text, nullable=True)
    lab_results = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)