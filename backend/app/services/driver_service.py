from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg
from app.repositories import driver_repository, trip_repository


class DriverNotFoundError(Exception):
    pass


class DriverLicenseExistsError(Exception):
    pass


class DriverStatusError(Exception):
    pass


class DriverLicenseExpiredError(Exception):
    pass


async def create_driver(conn: asyncpg.Connection, full_name: str, license_number: str,
                         license_category: str, license_expiry_date: date,
                         phone: Optional[str] = None, email: Optional[str] = None) -> dict:
    existing = await driver_repository.get_driver_by_license(conn, license_number)
    if existing:
        raise DriverLicenseExistsError(f"Driver with license {license_number} already exists")
    
    return await driver_repository.create_driver(
        conn, full_name, license_number, license_category, 
        license_expiry_date, phone, email
    )


async def get_driver(conn: asyncpg.Connection, driver_id: UUID) -> dict:
    driver = await driver_repository.get_driver_by_id(conn, driver_id)
    if not driver:
        raise DriverNotFoundError(f"Driver {driver_id} not found")
    return driver


async def get_drivers(conn: asyncpg.Connection, status: Optional[str] = None,
                      license_valid: Optional[bool] = None,
                      limit: int = 100, offset: int = 0) -> dict:
    drivers = await driver_repository.get_drivers(conn, status, license_valid, limit, offset)
    total = await driver_repository.count_drivers(conn, status, license_valid)
    return {"drivers": drivers, "total": total}


async def update_driver(conn: asyncpg.Connection, driver_id: UUID, **kwargs) -> dict:
    driver = await driver_repository.get_driver_by_id(conn, driver_id)
    if not driver:
        raise DriverNotFoundError(f"Driver {driver_id} not found")
    
    updated = await driver_repository.update_driver(conn, driver_id, **kwargs)
    return updated


async def update_driver_status(conn: asyncpg.Connection, driver_id: UUID, 
                                status: str) -> dict:
    driver = await driver_repository.get_driver_by_id(conn, driver_id)
    if not driver:
        raise DriverNotFoundError(f"Driver {driver_id} not found")
    
    current_status = driver["status"]
    valid_transitions = {
        "off_duty": ["on_duty", "suspended"],
        "on_duty": ["off_duty", "on_trip", "suspended"],
        "on_trip": ["on_duty", "off_duty"],
        "suspended": ["off_duty"]
    }
    
    if status not in valid_transitions.get(current_status, []) and status != current_status:
        raise DriverStatusError(
            f"Invalid status transition from {current_status} to {status}"
        )
    
    updated = await driver_repository.update_driver_status(conn, driver_id, status)
    return updated


async def delete_driver(conn: asyncpg.Connection, driver_id: UUID) -> bool:
    driver = await driver_repository.get_driver_by_id(conn, driver_id)
    if not driver:
        raise DriverNotFoundError(f"Driver {driver_id} not found")
    
    if driver["status"] == "on_trip":
        raise DriverStatusError("Cannot delete driver that is on trip")
    
    return await driver_repository.delete_driver(conn, driver_id)


async def get_driver_performance(conn: asyncpg.Connection, driver_id: UUID) -> dict:
    driver = await driver_repository.get_driver_by_id(conn, driver_id)
    if not driver:
        raise DriverNotFoundError(f"Driver {driver_id} not found")
    
    recent_trips = await trip_repository.get_driver_trips(conn, driver_id, limit=10)
    
    completion_rate = 0.0
    if driver["total_trips"] > 0:
        completion_rate = (driver["completed_trips"] / driver["total_trips"]) * 100
    
    return {
        "driver": driver,
        "completion_rate": completion_rate,
        "recent_trips": recent_trips
    }


async def get_available_drivers(conn: asyncpg.Connection, 
                                 license_category: Optional[str] = None) -> List[dict]:
    """Get drivers available for assignment (on_duty or off_duty, valid license)"""
    drivers = await driver_repository.get_drivers(conn, license_valid=True)
    available = [d for d in drivers if d["status"] in ("on_duty", "off_duty")]
    
    if license_category:
        # Filter by license category (simplified - category should match or be higher)
        available = [d for d in available if d["license_category"] == license_category]
    
    return available


async def validate_driver_for_assignment(conn: asyncpg.Connection, driver_id: UUID,
                                          vehicle_type: str) -> bool:
    """Check if driver can be assigned to a trip"""
    driver = await driver_repository.get_driver_by_id(conn, driver_id)
    if not driver:
        raise DriverNotFoundError(f"Driver {driver_id} not found")
    
    # Check license expiry
    if driver["license_expiry_date"] < date.today():
        raise DriverLicenseExpiredError("Driver's license has expired")
    
    # Check status
    if driver["status"] not in ("on_duty", "off_duty"):
        raise DriverStatusError(f"Driver is not available (status: {driver['status']})")
    
    # License category validation (simplified mapping)
    category_vehicle_map = {
        "A": ["bike"],
        "B": ["car", "van"],
        "C": ["truck", "van"],
        "D": ["truck", "trailer"],
        "E": ["truck", "trailer"]
    }
    
    allowed_vehicles = category_vehicle_map.get(driver["license_category"], [])
    if vehicle_type.lower() not in allowed_vehicles:
        raise DriverStatusError(
            f"Driver's license category {driver['license_category']} does not permit {vehicle_type}"
        )
    
    return True


async def get_expiring_licenses(conn: asyncpg.Connection, days: int = 30) -> List[dict]:
    return await driver_repository.get_expiring_licenses(conn, days)
