from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime, date
from decimal import Decimal


class DashboardKPIs(BaseModel):
    total_vehicles: int
    available_vehicles: int
    on_trip_vehicles: int
    in_shop_vehicles: int
    out_of_service_vehicles: int
    utilization_rate: float
    total_drivers: int
    available_drivers: int
    on_trip_drivers: int
    pending_trips: int
    active_trips: int
    completed_trips_today: int
    maintenance_alerts: int
    license_expiry_alerts: int


class Alert(BaseModel):
    type: str
    severity: str
    entity_id: UUID
    entity_name: str
    message: str
    date: Optional[date] = None


class AlertsResponse(BaseModel):
    alerts: List[Alert]
    total: int


class FuelEfficiency(BaseModel):
    vehicle_id: UUID
    vehicle_name: str
    vehicle_plate: str
    total_distance_km: Decimal
    total_fuel_liters: Decimal
    efficiency_kmpl: Optional[Decimal]


class VehicleROI(BaseModel):
    vehicle_id: UUID
    vehicle_name: str
    vehicle_plate: str
    purchase_cost: Optional[Decimal]
    total_revenue: Decimal
    total_fuel_cost: Decimal
    total_maintenance_cost: Decimal
    total_expenses: Decimal
    net_profit: Decimal
    roi_percentage: Optional[Decimal]


class FleetUtilization(BaseModel):
    date: date
    total_vehicles: int
    vehicles_on_trip: int
    utilization_percentage: float


class ExportRequest(BaseModel):
    report_type: str
    format: str = "csv"
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    vehicle_id: Optional[UUID] = None
