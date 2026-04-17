"""
Pharmacy Service Entrypoint: Drug Inventory + Prescription Orders
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware  # ✅ Tambah import ini
from sqlalchemy.orm import Session
from typing import List, Optional

# ✅ FIXED: Gunakan RELATIVE import (bukan 'from app.xxx')
from .database import Base, engine, get_db
from .models import Drug, PrescriptionOrder, OrderStatus
from .schemas import (
    DrugCreate, DrugResponse,
    PrescriptionOrderCreate, PrescriptionOrderResponse
)

# Initialize tables (development only)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MediTrack Pharmacy Service")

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

# ========== DRUG MANAGEMENT ==========


@app.post("/api/v1/drugs/", response_model=DrugResponse, status_code=201)
def add_drug(data: DrugCreate, db: Session = Depends(get_db)):
    if db.query(Drug).filter(Drug.name == data.name).first():
        raise HTTPException(400, "Drug already exists")
    drug = Drug(**data.model_dump())
    db.add(drug)
    db.commit()
    db.refresh(drug)
    return drug


@app.get("/api/v1/drugs/", response_model=List[DrugResponse])
def list_drugs(skip: int = 0, limit: int = 50, in_stock: Optional[bool] = None, db: Session = Depends(get_db)):
    q = db.query(Drug)
    if in_stock is not None:
        q = q.filter(Drug.stock > 0) if in_stock else q.filter(Drug.stock == 0)
    return q.offset(skip).limit(limit).all()


@app.get("/api/v1/drugs/{drug_id}", response_model=DrugResponse)
def get_drug(drug_id: int, db: Session = Depends(get_db)):
    drug = db.query(Drug).filter(Drug.id == drug_id).first()
    if not drug:
        raise HTTPException(404, "Drug not found")
    return drug


@app.patch("/api/v1/drugs/{drug_id}/stock", response_model=DrugResponse)
def update_stock(drug_id: int, quantity: int, db: Session = Depends(get_db)):
    drug = db.query(Drug).filter(Drug.id == drug_id).first()
    if not drug:
        raise HTTPException(404, "Drug not found")
    drug.stock += quantity
    if drug.stock < 0:
        raise HTTPException(400, "Insufficient stock")
    db.commit()
    db.refresh(drug)
    return drug

# ========== PRESCRIPTION ORDERS ==========


@app.post("/api/v1/orders/", response_model=PrescriptionOrderResponse, status_code=201)
def create_order(data: PrescriptionOrderCreate, db: Session = Depends(get_db)):
    drug = db.query(Drug).filter(Drug.id == data.drug_id).first()
    if not drug:
        raise HTTPException(404, "Drug not found")
    if drug.stock < data.quantity:
        raise HTTPException(
            400, f"Insufficient stock. Available: {drug.stock}")

    total_price = drug.price * data.quantity

    order = PrescriptionOrder(
        record_id=data.record_id,
        patient_id=data.patient_id,
        drug_id=data.drug_id,
        quantity=data.quantity,
        total_price=total_price,
        notes=data.notes
    )
    drug.stock -= data.quantity

    db.add(order)
    db.commit()
    db.refresh(order)

    print(
        f"[EVENT] PrescriptionOrderCreated -> order:{order.id} patient:{order.patient_id}")
    return order


@app.get("/api/v1/orders/", response_model=List[PrescriptionOrderResponse])
def list_orders(patient_id: Optional[int] = None, status: Optional[str] = None,
                skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    q = db.query(PrescriptionOrder)
    if patient_id:
        q = q.filter(PrescriptionOrder.patient_id == patient_id)
    if status:
        q = q.filter(PrescriptionOrder.status == status)
    return q.offset(skip).limit(limit).all()


@app.patch("/api/v1/orders/{order_id}/status", response_model=PrescriptionOrderResponse)
def update_order_status(order_id: int, status: str, db: Session = Depends(get_db)):
    order = db.query(PrescriptionOrder).filter(
        PrescriptionOrder.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    try:
        order.status = OrderStatus(status)
    except ValueError:
        raise HTTPException(
            400, f"Invalid status. Options: {[s.value for s in OrderStatus]}")
    db.commit()
    db.refresh(order)
    return order


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "pharmacy-service"}
