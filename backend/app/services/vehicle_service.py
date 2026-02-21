from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg
from app.repositories import vehicle_repository


class VehicleNotFoundError(Exception):
    pass


class VehiclePlateExistsError(Exception):
    pass


class VehicleStatusError(Exception):
    pass


async def create_vehicle(conn: asyncpg.Connection, name: str, license_plate: str,
                          vehicle_type: str, max_capacity_kg: Decimal,
                          odometer_km: Decimal = Decimal("0"),
                          region: Optional[str] = None,
                          purchase_date: Optional[date] = None,
                          purchase_cost: Optional[Decimal] = None) -> dict:
    existing = await vehicle_repository.get_vehicle_by_plate(conn, license_plate)
    if existing:
        raise VehiclePlateExistsError(f"Vehicle with plate {license_plate} already exists")
    
    return await vehicle_repository.create_vehicle(
        conn, name, license_plate, vehicle_type, max_capacity_kg,
        odometer_km, region, purchase_date, purchase_cost
    )


async def get_vehicle(conn: asyncpg.Connection, vehicle_id: UUID) -> dict:
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, vehicle_id)
    if not vehicle:
        raise VehicleNotFoundError(f"Vehicle {vehicle_id} not found")
    return vehicle


async def get_vehicles(conn: asyncpg.Connection, status: Optional[str] = None,
                       vehicle_type: Optional[str] = None, region: Optional[str] = None,
                       limit: int = 100, offset: int = 0) -> dict:
    vehicles = await vehicle_repository.get_vehicles(conn, status, vehicle_type, region, limit, offset)
    total = await vehicle_repository.count_vehicles(conn, status, vehicle_type, region)
    return {"vehicles": vehicles, "total": total}


async def update_vehicle(conn: asyncpg.Connection, vehicle_id: UUID, **kwargs) -> dict:
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, vehicle_id)
    if not vehicle:
        raise VehicleNotFoundError(f"Vehicle {vehicle_id} not found")
    
    updated = await vehicle_repository.update_vehicle(conn, vehicle_id, **kwargs)
    return updated


async def update_vehicle_status(conn: asyncpg.Connection, vehicle_id: UUID, 
                                 status: str) -> dict:
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, vehicle_id)
    if not vehicle:
        raise VehicleNotFoundError(f"Vehicle {vehicle_id} not found")
    
    # Validate status transitions
    current_status = vehicle["status"]
    valid_transitions = {
        "available": ["on_trip", "in_shop", "out_of_service"],
        "on_trip": ["available", "in_shop"],
        "in_shop": ["available", "out_of_service"],
        "out_of_service": ["available", "in_shop"]
    }
    
    if status not in valid_transitions.get(current_status, []) and status != current_status:
        raise VehicleStatusError(
            f"Invalid status transition from {current_status} to {status}"
        )
    
    updated = await vehicle_repository.update_vehicle_status(conn, vehicle_id, status)
    return updated


async def delete_vehicle(conn: asyncpg.Connection, vehicle_id: UUID) -> bool:
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, vehicle_id)
    if not vehicle:
        raise VehicleNotFoundError(f"Vehicle {vehicle_id} not found")
    
    if vehicle["status"] == "on_trip":
        raise VehicleStatusError("Cannot delete vehicle that is on trip")
    
    return await vehicle_repository.delete_vehicle(conn, vehicle_id)


async def get_available_vehicles(conn: asyncpg.Connection) -> List[dict]:
    return await vehicle_repository.get_vehicles(conn, status="available")
