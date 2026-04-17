"""
Payment Service Entrypoint: Transactions + Invoices + Insurance Claims
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import uuid
import json
from database import Base, engine, get_db
from fastapi.middleware.cors import CORSMiddleware  # ✅ Tambah import ini
from models import Transaction, Invoice, PaymentStatus, PaymentMethod
from schemas import (
    TransactionCreate, TransactionResponse,
    InvoiceCreate, InvoiceResponse
)

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack Payment Service")


# ✅ CORS CONFIGURATION - Tambah ini setelah app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",  # Frontend port (sesuaikan)
        "http://localhost:8090",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:8090",
        "*",  # ⚠️ Hapus di production! Hanya untuk development
    ],
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, PUT, PATCH, DELETE
    allow_headers=["*"],  # Content-Type, Authorization, dll
)
# ========== TRANSACTIONS ==========


@app.post("/api/v1/transactions/", response_model=TransactionResponse, status_code=201)
def create_transaction(data: TransactionCreate, db: Session = Depends(get_db)):
    # Validate payment method enum
    try:
        method_enum = PaymentMethod(data.payment_method)
    except ValueError:
        raise HTTPException(
            400, f"Invalid payment_method. Options: {[m.value for m in PaymentMethod]}")

    txn = Transaction(
        appointment_id=data.appointment_id,
        patient_id=data.patient_id,
        amount=data.amount,
        payment_method=method_enum,
        notes=data.notes
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)

    # 🔀 Event placeholder for analytics
    print(f"[EVENT] TransactionCreated -> txn:{txn.id} amount:{txn.amount}")
    return txn


@app.get("/api/v1/transactions/", response_model=List[TransactionResponse])
def list_transactions(patient_id: Optional[int] = None, status: Optional[str] = None,
                      skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    q = db.query(Transaction)
    if patient_id:
        q = q.filter(Transaction.patient_id == patient_id)
    if status:
        q = q.filter(Transaction.status == status)
    return q.offset(skip).limit(limit).all()


@app.patch("/api/v1/transactions/{txn_id}/status", response_model=TransactionResponse)
def update_transaction_status(txn_id: int, status: str, external_ref: Optional[str] = None,
                              db: Session = Depends(get_db)):
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(404, "Transaction not found")
    try:
        txn.status = PaymentStatus(status)
        if external_ref:
            txn.external_ref = external_ref
        if txn.status == PaymentStatus.PAID:
            txn.updated_at = datetime.utcnow()
    except ValueError:
        raise HTTPException(
            400, f"Invalid status. Options: {[s.value for s in PaymentStatus]}")
    db.commit()
    db.refresh(txn)
    return txn

# ========== INVOICES ==========


@app.post("/api/v1/invoices/", response_model=InvoiceResponse, status_code=201)
def create_invoice(data: InvoiceCreate, db: Session = Depends(get_db)):
    # Validate transaction exists
    txn = db.query(Transaction).filter(
        Transaction.id == data.transaction_id).first()
    if not txn:
        raise HTTPException(404, "Transaction not found")

    invoice = Invoice(
        transaction_id=data.transaction_id,
        invoice_number=f"INV-{uuid.uuid4().hex[:8].upper()}",
        items=data.items,
        total_amount=data.total_amount,
        due_at=datetime.utcnow() + timedelta(days=data.due_days)
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice


@app.get("/api/v1/invoices/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(404, "Invoice not found")
    return inv

# ========== INSURANCE CLAIMS ==========


@app.post("/api/v1/claims/{txn_id}/submit", response_model=TransactionResponse)
def submit_insurance_claim(txn_id: int, claim_provider: str, claim_reference: str,
                           db: Session = Depends(get_db)):
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(404, "Transaction not found")
    if txn.payment_method != PaymentMethod.INSURANCE:
        raise HTTPException(400, "Only insurance payments can submit claims")

    txn.insurance_claim_id = f"{claim_provider}:{claim_reference}"
    txn.status = PaymentStatus.CLAIMED
    db.commit()
    db.refresh(txn)

    print(
        f"[EVENT] InsuranceClaimSubmitted -> txn:{txn.id} ref:{txn.insurance_claim_id}")
    return txn
