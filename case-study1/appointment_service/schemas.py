"""
Pydantic v2 DTOs - FIXED: patient_id/doctor_id as int
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class AppointmentBase(BaseModel):
    patient_id: int = Field(..., gt=0, description="User ID from user-service")
    doctor_id: int = Field(..., gt=0,
                           description="Doctor ID from user-service")
    scheduled_at: datetime
    notes: Optional[str] = Field(None, max_length=500)


class AppointmentCreate(AppointmentBase):
    pass


class AppointmentUpdate(BaseModel):
    status: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    notes: Optional[str] = None


class AppointmentResponse(AppointmentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
