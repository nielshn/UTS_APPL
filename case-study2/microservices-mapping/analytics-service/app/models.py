"""
Analytics Service Entities
Aggregated metrics for dashboard & trend analysis
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Index, JSON  # ✅ Added JSON
from .database import Base


class Metric(Base):
    __tablename__ = "metrics"  # ✅ Double underscore

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    metric_name = Column(String(100), nullable=False, index=True)
    metric_value = Column(Float, nullable=False)
    dimension = Column(String(100), nullable=True,
                       comment="e.g., doctor_id, region, drug_category")
    dimension_value = Column(String(100), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # ✅ FIXED: Gunakan JSON type (bukan Text) agar auto-serialize/deserialize
    extra_metadata = Column(JSON, nullable=True,
                            comment="JSON object for additional context")

    # Composite index for time-series queries
    __table_args__ = (
        Index('idx_metric_time', 'metric_name', 'timestamp'),
        Index('idx_dimension', 'dimension', 'dimension_value'),
    )


class AggregateReport(Base):
    __tablename__ = "aggregate_reports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    report_type = Column(String(50), nullable=False)
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    report_data = Column("data", JSON, nullable=False,  # ✅ JSON type
                         comment="JSON object of aggregated results")
    generated_at = Column(DateTime, default=datetime.utcnow)
