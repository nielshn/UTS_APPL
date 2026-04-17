"""
EHR Service DTOs
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class EHRCreate(BaseModel):
    patient_id: int = Field(..., gt=0)
    doctor_id: int = Field(..., gt=0)
    diagnosis: str = Field(..., min_length=5)
    prescription: Optional[str] = None
    lab_results: Optional[str] = None


class EHRUpdate(BaseModel):
    diagnosis: Optional[str] = None
    prescription: Optional[str] = None
    lab_results: Optional[str] = None


class EHRResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_id: int
    doctor_id: int
    diagnosis: str
    prescription: Optional[str]
    lab_results: Optional[str]
    created_at: datetime
    updated_at: datetime
