"""
Payment Service Entities
Handles transactions, invoices, insurance claims
"""
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, Integer, String, DateTime, Float, Enum as SAEnum, Text
from database import Base


class PaymentStatus(str, PyEnum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"
    CLAIMED = "claimed"


class PaymentMethod(str, PyEnum):
    CARD = "card"
    BANK_TRANSFER = "bank_transfer"
    E_WALLET = "e_wallet"
    INSURANCE = "insurance"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    appointment_id = Column(Integer, nullable=False,
                            index=True, comment="Ref: appointment-service")
    patient_id = Column(Integer, nullable=False, index=True,
                        comment="Ref: user-service")
    amount = Column(Float, nullable=False)
    payment_method = Column(SAEnum(PaymentMethod), nullable=False)
    status = Column(SAEnum(PaymentStatus), default=PaymentStatus.PENDING)
    external_ref = Column(String(100), nullable=True,
                          comment="Stripe/Midtrans transaction ID")
    insurance_claim_id = Column(
        String(100), nullable=True, comment="BPJS/Asuransi claim reference")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    transaction_id = Column(Integer, nullable=False, unique=True, index=True)
    invoice_number = Column(String(50), nullable=False, unique=True)
    items = Column(Text, nullable=False, comment="JSON string of line items")
    total_amount = Column(Float, nullable=False)
    issued_at = Column(DateTime, default=datetime.utcnow)
    due_at = Column(DateTime, nullable=False)
    paid_at = Column(DateTime, nullable=True)
