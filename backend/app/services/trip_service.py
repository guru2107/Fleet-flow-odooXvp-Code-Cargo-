from typing import Optional
from uuid import UUID
from datetime import datetime, date
from decimal import Decimal
import asyncpg
from app.repositories import trip_repository, vehicle_repository, driver_repository
from app.services import vehicle_service, driver_service


class TripNotFoundError(Exception):
    pass


class TripValidationError(Exception):
    pass


class TripStatusError(Exception):
    pass


async def create_trip(conn: asyncpg.Connection, vehicle_id: UUID, driver_id: UUID,
                      origin: str, destination: str, cargo_weight_kg: Decimal,
                      cargo_description: Optional[str] = None,
                      scheduled_departure: Optional[datetime] = None,
                      created_by: Optional[UUID] = None) -> dict:
    # Validate vehicle exists and is available
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, vehicle_id)
    if not vehicle:
        raise TripValidationError(f"Vehicle {vehicle_id} not found")
    
    if vehicle["status"] != "available":
        raise TripValidationError(f"Vehicle is not available (status: {vehicle['status']})")
    
    # Validate cargo weight
    if cargo_weight_kg > vehicle["max_capacity_kg"]:
        raise TripValidationError(
            f"Cargo weight ({cargo_weight_kg}kg) exceeds vehicle capacity ({vehicle['max_capacity_kg']}kg)"
        )
    
    # Validate driver
    driver = await driver_repository.get_driver_by_id(conn, driver_id)
    if not driver:
        raise TripValidationError(f"Driver {driver_id} not found")
    
    if driver["status"] not in ("on_duty", "off_duty"):
        raise TripValidationError(f"Driver is not available (status: {driver['status']})")
    
    # Validate license expiry
    if driver["license_expiry_date"] < date.today():
        raise TripValidationError("Driver's license has expired")
    
    # Create trip
    trip = await trip_repository.create_trip(
        conn, vehicle_id, driver_id, origin, destination, cargo_weight_kg,
        cargo_description, scheduled_departure, created_by
    )
    
    # Increment driver's total trips
    await driver_repository.increment_driver_trips(conn, driver_id, completed=False)
    
    return await trip_repository.get_trip_by_id(conn, trip["id"])


async def get_trip(conn: asyncpg.Connection, trip_id: UUID) -> dict:
    trip = await trip_repository.get_trip_by_id(conn, trip_id)
    if not trip:
        raise TripNotFoundError(f"Trip {trip_id} not found")
    return trip


async def get_trips(conn: asyncpg.Connection, status: Optional[str] = None,
                    vehicle_id: Optional[UUID] = None, driver_id: Optional[UUID] = None,
                    limit: int = 100, offset: int = 0) -> dict:
    trips = await trip_repository.get_trips(conn, status, vehicle_id, driver_id, limit, offset)
    total = await trip_repository.count_trips(conn, status, vehicle_id, driver_id)
    return {"trips": trips, "total": total}


async def update_trip(conn: asyncpg.Connection, trip_id: UUID, **kwargs) -> dict:
    trip = await trip_repository.get_trip_by_id(conn, trip_id)
    if not trip:
        raise TripNotFoundError(f"Trip {trip_id} not found")
    
    if trip["status"] not in ("draft",):
        raise TripStatusError("Can only update trips in draft status")
    
    # Validate cargo weight if being updated
    if "cargo_weight_kg" in kwargs:
        vehicle = await vehicle_repository.get_vehicle_by_id(conn, trip["vehicle_id"])
        if kwargs["cargo_weight_kg"] > vehicle["max_capacity_kg"]:
            raise TripValidationError(
                f"Cargo weight ({kwargs['cargo_weight_kg']}kg) exceeds vehicle capacity"
            )
    
    return await trip_repository.update_trip(conn, trip_id, **kwargs)


async def dispatch_trip(conn: asyncpg.Connection, trip_id: UUID) -> dict:
    """Dispatch a trip - changes vehicle and driver status to on_trip"""
    trip = await trip_repository.get_trip_by_id(conn, trip_id)
    if not trip:
        raise TripNotFoundError(f"Trip {trip_id} not found")
    
    if trip["status"] != "draft":
        raise TripStatusError(f"Cannot dispatch trip with status {trip['status']}")
    
    # Re-validate vehicle availability
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, trip["vehicle_id"])
    if vehicle["status"] != "available":
        raise TripValidationError(f"Vehicle is no longer available (status: {vehicle['status']})")
    
    # Re-validate driver availability
    driver = await driver_repository.get_driver_by_id(conn, trip["driver_id"])
    if driver["status"] not in ("on_duty", "off_duty"):
        raise TripValidationError(f"Driver is no longer available (status: {driver['status']})")
    
    if driver["license_expiry_date"] < date.today():
        raise TripValidationError("Driver's license has expired")
    
    # Update vehicle status to on_trip
    await vehicle_repository.update_vehicle_status(conn, trip["vehicle_id"], "on_trip")
    
    # Update driver status to on_trip
    await driver_repository.update_driver_status(conn, trip["driver_id"], "on_trip")
    
    # Dispatch the trip
    start_odometer = vehicle["odometer_km"]
    updated_trip = await trip_repository.dispatch_trip(conn, trip_id, start_odometer)
    
    return updated_trip


async def complete_trip(conn: asyncpg.Connection, trip_id: UUID,
                        end_odometer: Decimal, distance_km: Optional[Decimal] = None,
                        actual_arrival: Optional[datetime] = None) -> dict:
    """Complete a trip - resets vehicle and driver status"""
    trip = await trip_repository.get_trip_by_id(conn, trip_id)
    if not trip:
        raise TripNotFoundError(f"Trip {trip_id} not found")
    
    if trip["status"] not in ("dispatched", "in_progress"):
        raise TripStatusError(f"Cannot complete trip with status {trip['status']}")
    
    # Calculate distance if not provided
    if distance_km is None and trip["start_odometer"]:
        distance_km = end_odometer - trip["start_odometer"]
    
    # Complete the trip
    updated_trip = await trip_repository.complete_trip(
        conn, trip_id, end_odometer, distance_km, actual_arrival
    )
    
    # Update vehicle status back to available and update odometer
    await vehicle_repository.update_vehicle(conn, trip["vehicle_id"], 
                                            status="available", odometer_km=end_odometer)
    
    # Update driver status back to on_duty and increment completed trips
    await driver_repository.update_driver_status(conn, trip["driver_id"], "on_duty")
    
    return updated_trip


async def cancel_trip(conn: asyncpg.Connection, trip_id: UUID) -> dict:
    """Cancel a trip - resets vehicle and driver status if dispatched"""
    trip = await trip_repository.get_trip_by_id(conn, trip_id)
    if not trip:
        raise TripNotFoundError(f"Trip {trip_id} not found")
    
    if trip["status"] not in ("draft", "dispatched"):
        raise TripStatusError(f"Cannot cancel trip with status {trip['status']}")
    
    # If trip was dispatched, reset vehicle and driver status
    if trip["status"] == "dispatched":
        await vehicle_repository.update_vehicle_status(conn, trip["vehicle_id"], "available")
        await driver_repository.update_driver_status(conn, trip["driver_id"], "on_duty")
    
    updated_trip = await trip_repository.cancel_trip(conn, trip_id)
    return updated_trip


async def delete_trip(conn: asyncpg.Connection, trip_id: UUID) -> bool:
    trip = await trip_repository.get_trip_by_id(conn, trip_id)
    if not trip:
        raise TripNotFoundError(f"Trip {trip_id} not found")
    
    if trip["status"] != "draft":
        raise TripStatusError("Can only delete trips in draft status")
    
    return await trip_repository.delete_trip(conn, trip_id)
