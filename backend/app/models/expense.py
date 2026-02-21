from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime, date
from decimal import Decimal
from enum import Enum


class ExpenseType(str, Enum):
    FUEL = "fuel"
    TOLL = "toll"
    PARKING = "parking"
    OTHER = "other"


class ExpenseCreate(BaseModel):
    vehicle_id: UUID
    trip_id: Optional[UUID] = None
    expense_type: ExpenseType
    amount: Decimal
    fuel_liters: Optional[Decimal] = None
    odometer_reading: Optional[Decimal] = None
    expense_date: date
    notes: Optional[str] = None


class ExpenseResponse(BaseModel):
    id: UUID
    vehicle_id: UUID
    trip_id: Optional[UUID]
    vehicle_name: Optional[str] = None
    vehicle_plate: Optional[str] = None
    expense_type: str
    amount: Decimal
    fuel_liters: Optional[Decimal]
    odometer_reading: Optional[Decimal]
    expense_date: date
    notes: Optional[str]
    created_at: datetime


class ExpenseListResponse(BaseModel):
    expenses: List[ExpenseResponse]
    total: int


class VehicleCostSummary(BaseModel):
    vehicle_id: UUID
    vehicle_name: str
    vehicle_plate: str
    total_fuel_cost: Decimal
    total_fuel_liters: Decimal
    total_maintenance_cost: Decimal
    total_other_costs: Decimal
    total_operational_cost: Decimal
    total_distance_km: Decimal
    fuel_efficiency_kmpl: Optional[Decimal]
    cost_per_km: Optional[Decimal]
