from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg
from app.repositories import maintenance_repository, vehicle_repository


class MaintenanceNotFoundError(Exception):
    pass


async def create_maintenance(conn: asyncpg.Connection, vehicle_id: UUID,
                              service_type: str, description: str, service_date: date,
                              cost: Optional[Decimal] = None,
                              odometer_at_service: Optional[Decimal] = None,
                              performed_by: Optional[str] = None,
                              next_service_date: Optional[date] = None) -> dict:
    # Validate vehicle exists
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, vehicle_id)
    if not vehicle:
        raise ValueError(f"Vehicle {vehicle_id} not found")
    
    # Create maintenance log
    log = await maintenance_repository.create_maintenance(
        conn, vehicle_id, service_type, description, service_date,
        cost, odometer_at_service, performed_by, next_service_date
    )
    
    # Auto-update vehicle status to in_shop
    await vehicle_repository.update_vehicle_status(conn, vehicle_id, "in_shop")
    
    return await maintenance_repository.get_maintenance_by_id(conn, log["id"])


async def get_maintenance(conn: asyncpg.Connection, maintenance_id: UUID) -> dict:
    log = await maintenance_repository.get_maintenance_by_id(conn, maintenance_id)
    if not log:
        raise MaintenanceNotFoundError(f"Maintenance log {maintenance_id} not found")
    return log


async def get_maintenance_logs(conn: asyncpg.Connection, 
                                vehicle_id: Optional[UUID] = None,
                                from_date: Optional[date] = None,
                                to_date: Optional[date] = None,
                                limit: int = 100, offset: int = 0) -> dict:
    logs = await maintenance_repository.get_maintenance_logs(
        conn, vehicle_id, from_date, to_date, limit, offset
    )
    total = await maintenance_repository.count_maintenance(conn, vehicle_id, from_date, to_date)
    return {"logs": logs, "total": total}


async def get_upcoming_maintenance(conn: asyncpg.Connection, days: int = 30) -> List[dict]:
    return await maintenance_repository.get_upcoming_maintenance(conn, days)


async def get_overdue_maintenance(conn: asyncpg.Connection) -> List[dict]:
    return await maintenance_repository.get_overdue_maintenance(conn)
