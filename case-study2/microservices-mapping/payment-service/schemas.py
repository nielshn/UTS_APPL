"""
Payment Service DTOs
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class TransactionCreate(BaseModel):
    appointment_id: int = Field(..., gt=0)
    patient_id: int = Field(..., gt=0)
    amount: float = Field(..., gt=0)
    payment_method: str = Field(...,
                                pattern="^(card|bank_transfer|e_wallet|insurance)$")
    notes: Optional[str] = None


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    appointment_id: int
    patient_id: int
    amount: float
    payment_method: str
    status: str
    external_ref: Optional[str]
    insurance_claim_id: Optional[str]
    created_at: datetime
    updated_at: datetime


class InvoiceCreate(BaseModel):
    transaction_id: int = Field(..., gt=0)
    items: str = Field(..., description="JSON string of line items")
    total_amount: float = Field(..., gt=0)
    due_days: int = Field(default=7, ge=1, le=30)


class InvoiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    transaction_id: int
    invoice_number: str
    items: str
    total_amount: float
    issued_at: datetime
    due_at: datetime
    paid_at: Optional[datetime]
