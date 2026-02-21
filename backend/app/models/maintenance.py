from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime, date
from decimal import Decimal
from enum import Enum


class ServiceType(str, Enum):
    ROUTINE = "routine"
    REPAIR = "repair"
    INSPECTION = "inspection"
    EMERGENCY = "emergency"


class MaintenanceCreate(BaseModel):
    vehicle_id: UUID
    service_type: ServiceType
    description: str
    cost: Optional[Decimal] = None
    service_date: date
    odometer_at_service: Optional[Decimal] = None
    performed_by: Optional[str] = None
    next_service_date: Optional[date] = None


class MaintenanceResponse(BaseModel):
    id: UUID
    vehicle_id: UUID
    vehicle_name: Optional[str] = None
    vehicle_plate: Optional[str] = None
    service_type: str
    description: str
    cost: Optional[Decimal]
    service_date: date
    odometer_at_service: Optional[Decimal]
    performed_by: Optional[str]
    next_service_date: Optional[date]
    created_at: datetime


class MaintenanceListResponse(BaseModel):
    logs: List[MaintenanceResponse]
    total: int


class UpcomingMaintenance(BaseModel):
    vehicle_id: UUID
    vehicle_name: str
    vehicle_plate: str
    next_service_date: date
    days_until: int
