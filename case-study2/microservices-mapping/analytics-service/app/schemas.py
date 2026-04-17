"""
Analytics Service DTOs - Pydantic v2
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class MetricCreate(BaseModel):
    metric_name: str = Field(..., min_length=2, max_length=100)
    metric_value: float = Field(..., ge=0)
    dimension: Optional[str] = Field(None, max_length=100)
    dimension_value: Optional[str] = Field(None, max_length=100)
    extra_metadata: Optional[Dict[str, Any]] = None  # ✅ Dict type


class MetricResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    metric_name: str
    metric_value: float
    dimension: Optional[str]
    dimension_value: Optional[str]
    timestamp: datetime
    # ✅ Dict type (match model)
    extra_metadata: Optional[Dict[str, Any]] = None


class DashboardQuery(BaseModel):
    metric_name: str
    start_date: datetime
    end_date: datetime
    dimension: Optional[str] = None
    dimension_value: Optional[str] = None
    aggregation: str = Field(
        default="sum", pattern="^(sum|avg|count|min|max)$")


class DashboardResponse(BaseModel):
    metric_name: str
    period: Dict[str, datetime]
    aggregation: str
    value: float
    breakdown: Optional[List[Dict[str, Any]]] = None
