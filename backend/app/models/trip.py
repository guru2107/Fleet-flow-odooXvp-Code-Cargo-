from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from decimal import Decimal
from enum import Enum


class TripStatus(str, Enum):
    DRAFT = "draft"
    DISPATCHED = "dispatched"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TripCreate(BaseModel):
    vehicle_id: UUID
    driver_id: UUID
    origin: str
    destination: str
    cargo_weight_kg: Decimal
    cargo_description: Optional[str] = None
    scheduled_departure: Optional[datetime] = None


class TripUpdate(BaseModel):
    origin: Optional[str] = None
    destination: Optional[str] = None
    cargo_weight_kg: Optional[Decimal] = None
    cargo_description: Optional[str] = None
    scheduled_departure: Optional[datetime] = None


class TripComplete(BaseModel):
    end_odometer: Decimal
    distance_km: Optional[Decimal] = None
    actual_arrival: Optional[datetime] = None


class TripResponse(BaseModel):
    id: UUID
    vehicle_id: UUID
    driver_id: UUID
    vehicle_name: Optional[str] = None
    vehicle_plate: Optional[str] = None
    driver_name: Optional[str] = None
    origin: str
    destination: str
    cargo_weight_kg: Decimal
    cargo_description: Optional[str]
    distance_km: Optional[Decimal]
    status: str
    scheduled_departure: Optional[datetime]
    actual_departure: Optional[datetime]
    actual_arrival: Optional[datetime]
    start_odometer: Optional[Decimal]
    end_odometer: Optional[Decimal]
    created_at: datetime
    updated_at: datetime


class TripListResponse(BaseModel):
    trips: List[TripResponse]
    total: int
