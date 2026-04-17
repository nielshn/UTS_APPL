"""
Pharmacy Service Entities
Manages drug inventory & prescription order processing
"""
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Enum as SAEnum, ForeignKey
from .database import Base  # ✅ Relative import


class OrderStatus(str, PyEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    PICKED_UP = "picked_up"
    CANCELLED = "cancelled"


class Drug(Base):
    __tablename__ = "drugs"  # ✅ Double underscore

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(500), nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0, nullable=False)
    requires_prescription = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)


class PrescriptionOrder(Base):
    __tablename__ = "prescription_orders"  # ✅ Double underscore

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    record_id = Column(Integer, nullable=False, index=True,
                       comment="Ref: ehr-service")
    patient_id = Column(Integer, nullable=False, index=True,
                        comment="Ref: user-service")
    drug_id = Column(Integer, ForeignKey("drugs.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)
    status = Column(SAEnum(OrderStatus), default=OrderStatus.PENDING)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)
