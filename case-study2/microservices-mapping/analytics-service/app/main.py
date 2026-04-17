"""
Analytics Service Entrypoint: Metrics Collection + Dashboard Queries
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware  # ✅ Tambah import ini
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

# ✅ Relative imports
from .database import Base, engine, get_db
from .models import Metric, AggregateReport
from .schemas import MetricCreate, MetricResponse, DashboardQuery, DashboardResponse

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack Analytics Service")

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

# ========== METRICS INGESTION ==========


@app.post("/api/v1/metrics/", response_model=MetricResponse, status_code=201)
def ingest_metric(data: MetricCreate, db: Session = Depends(get_db)):
    # ✅ FIXED: Langsung assign dict, SQLAlchemy JSON type handle serialization
    metric = Metric(
        metric_name=data.metric_name,
        metric_value=data.metric_value,
        dimension=data.dimension,
        dimension_value=data.dimension_value,
        extra_metadata=data.extra_metadata  # ✅ Dict, bukan JSON string
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric


@app.get("/api/v1/metrics/", response_model=List[MetricResponse])
def list_metrics(metric_name: Optional[str] = None,
                 start_date: Optional[datetime] = None,
                 end_date: Optional[datetime] = None,
                 skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    q = db.query(Metric)
    if metric_name:
        q = q.filter(Metric.metric_name == metric_name)
    if start_date:
        q = q.filter(Metric.timestamp >= start_date)
    if end_date:
        q = q.filter(Metric.timestamp <= end_date)
    return q.order_by(Metric.timestamp.desc()).offset(skip).limit(limit).all()

# ========== DASHBOARD QUERIES ==========


@app.post("/api/v1/dashboard/query", response_model=DashboardResponse)
def query_dashboard(data: DashboardQuery, db: Session = Depends(get_db)):
    agg_func = {
        "sum": func.sum,
        "avg": func.avg,
        "count": func.count,
        "min": func.min,
        "max": func.max
    }.get(data.aggregation, func.sum)

    q = db.query(agg_func(Metric.metric_value).label("value"))
    q = q.filter(Metric.metric_name == data.metric_name)
    q = q.filter(Metric.timestamp >= data.start_date)
    q = q.filter(Metric.timestamp <= data.end_date)

    breakdown = None
    if data.dimension and data.dimension_value:
        q = q.filter(Metric.dimension == data.dimension)
        q = q.filter(Metric.dimension_value == data.dimension_value)
    elif data.dimension:
        q = db.query(Metric.dimension_value, agg_func(
            Metric.metric_value).label("value"))
        q = q.filter(Metric.metric_name == data.metric_name)
        q = q.filter(Metric.timestamp >= data.start_date)
        q = q.filter(Metric.timestamp <= data.end_date)
        q = q.filter(Metric.dimension == data.dimension)
        q = q.group_by(Metric.dimension_value)
        results = q.all()
        breakdown = [{"dimension_value": r[0],
                      "value": float(r[1])} for r in results]

    result = q.first()
    value = float(result[0]) if result and result[0] is not None else 0.0

    return DashboardResponse(
        metric_name=data.metric_name,
        period={"start": data.start_date, "end": data.end_date},
        aggregation=data.aggregation,
        value=value,
        breakdown=breakdown
    )

# ========== PRE-BUILT REPORTS ==========


@app.get("/api/v1/reports/appointments/daily", response_model=Dict[str, Any])
def daily_appointment_report(date: datetime = Query(default_factory=datetime.utcnow),
                             db: Session = Depends(get_db)):
    start = date.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)

    metrics = db.query(Metric).filter(
        Metric.metric_name.in_(
            ["appointments.booked", "appointments.completed", "appointments.cancelled"]),
        Metric.timestamp >= start,
        Metric.timestamp < end
    ).all()

    return {
        "date": date.date().isoformat(),
        "metrics": {m.metric_name: m.metric_value for m in metrics},
        "generated_at": datetime.utcnow().isoformat()
    }


@app.post("/api/v1/events/subscribe")
def subscribe_event(event_type: str, webhook_url: str):
    print(f"[EVENT] Subscribed to {event_type} -> {webhook_url}")
    return {"status": "subscribed", "event_type": event_type}


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "analytics-service"}
