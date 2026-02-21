from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime, date
from decimal import Decimal
from enum import Enum


class VehicleType(str, Enum):
    TRUCK = "truck"
    VAN = "van"
    TRAILER = "trailer"
    BIKE = "bike"
    CAR = "car"


class VehicleStatus(str, Enum):
    AVAILABLE = "available"
    ON_TRIP = "on_trip"
    IN_SHOP = "in_shop"
    OUT_OF_SERVICE = "out_of_service"


class VehicleCreate(BaseModel):
    name: str
    license_plate: str
    vehicle_type: VehicleType
    max_capacity_kg: Decimal
    odometer_km: Decimal = Decimal("0")
    region: Optional[str] = None
    purchase_date: Optional[date] = None
    purchase_cost: Optional[Decimal] = None


class VehicleUpdate(BaseModel):
    name: Optional[str] = None
    vehicle_type: Optional[VehicleType] = None
    max_capacity_kg: Optional[Decimal] = None
    odometer_km: Optional[Decimal] = None
    region: Optional[str] = None
    purchase_date: Optional[date] = None
    purchase_cost: Optional[Decimal] = None


class VehicleStatusUpdate(BaseModel):
    status: VehicleStatus


class VehicleResponse(BaseModel):
    id: UUID
    name: str
    license_plate: str
    vehicle_type: str
    max_capacity_kg: Decimal
    odometer_km: Decimal
    status: str
    region: Optional[str]
    purchase_date: Optional[date]
    purchase_cost: Optional[Decimal]
    created_at: datetime
    updated_at: datetime


class VehicleListResponse(BaseModel):
    vehicles: List[VehicleResponse]
    total: int
