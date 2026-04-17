"""
Analytics Service Entities
Aggregated metrics for dashboard & trend analysis
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Index
from .database import Base  # ✅ Relative import


class Metric(Base):
    __tablename__ = "metrics"  # ✅ FIXED: Double underscore

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    metric_name = Column(String(100), nullable=False, index=True)
    metric_value = Column(Float, nullable=False)
    dimension = Column(String(100), nullable=True,
                       comment="e.g., doctor_id, region, drug_category")
    dimension_value = Column(String(100), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    metadata = Column(Text, nullable=True,
                      comment="JSON string for additional context")

    # Composite index for time-series queries
    __table_args__ = (
        Index('idx_metric_time', 'metric_name', 'timestamp'),
        Index('idx_dimension', 'dimension', 'dimension_value'),
    )


class AggregateReport(Base):
    __tablename__ = "aggregate_reports"  # ✅ FIXED: Double underscore

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    report_type = Column(String(50), nullable=False)  # daily, weekly, monthly
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    data = Column(Text, nullable=False,
                  comment="JSON string of aggregated results")
    generated_at = Column(DateTime, default=datetime.utcnow)
