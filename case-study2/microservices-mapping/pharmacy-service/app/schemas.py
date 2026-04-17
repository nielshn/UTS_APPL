"""
Pharmacy Service DTOs - Pydantic v2
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class DrugCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    requires_prescription: bool = True


class DrugResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str]
    price: float
    stock: int
    requires_prescription: bool
    created_at: datetime
    updated_at: datetime


class PrescriptionOrderCreate(BaseModel):
    record_id: int = Field(..., gt=0)
    patient_id: int = Field(..., gt=0)
    drug_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    notes: Optional[str] = None


class PrescriptionOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    record_id: int
    patient_id: int
    drug_id: int
    quantity: int
    total_price: float
    status: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime
