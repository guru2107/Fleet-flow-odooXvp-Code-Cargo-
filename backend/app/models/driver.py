from pydantic import BaseModel, EmailStr
from typing import Optional, List
from uuid import UUID
from datetime import datetime, date
from decimal import Decimal
from enum import Enum


class LicenseCategory(str, Enum):
    A = "A"  # Motorcycles
    B = "B"  # Light vehicles
    C = "C"  # Heavy vehicles/Trucks
    D = "D"  # Buses
    E = "E"  # Trailers


class DriverStatus(str, Enum):
    ON_DUTY = "on_duty"
    OFF_DUTY = "off_duty"
    ON_TRIP = "on_trip"
    SUSPENDED = "suspended"


class DriverCreate(BaseModel):
    full_name: str
    license_number: str
    license_category: LicenseCategory
    license_expiry_date: date
    phone: Optional[str] = None
    email: Optional[EmailStr] = None


class DriverUpdate(BaseModel):
    full_name: Optional[str] = None
    license_category: Optional[LicenseCategory] = None
    license_expiry_date: Optional[date] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    status: Optional[DriverStatus] = None
    safety_score: Optional[Decimal] = None


class DriverResponse(BaseModel):
    id: UUID
    full_name: str
    license_number: str
    license_category: str
    license_expiry_date: date
    phone: Optional[str]
    email: Optional[str]
    status: str
    safety_score: Decimal
    total_trips: int
    completed_trips: int
    created_at: datetime
    updated_at: datetime
    
    @property
    def is_license_valid(self) -> bool:
        return self.license_expiry_date >= date.today()
    
    @property
    def completion_rate(self) -> float:
        if self.total_trips == 0:
            return 0.0
        return (self.completed_trips / self.total_trips) * 100


class DriverListResponse(BaseModel):
    drivers: List[DriverResponse]
    total: int


class DriverPerformance(BaseModel):
    driver: DriverResponse
    completion_rate: float
    recent_trips: List[dict]
