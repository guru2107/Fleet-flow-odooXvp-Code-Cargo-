from typing import Optional, List
from uuid import UUID
from datetime import datetime
from decimal import Decimal
import asyncpg


async def create_trip(conn: asyncpg.Connection, vehicle_id: UUID, driver_id: UUID,
                      origin: str, destination: str, cargo_weight_kg: Decimal,
                      cargo_description: Optional[str] = None,
                      scheduled_departure: Optional[datetime] = None,
                      created_by: Optional[UUID] = None) -> dict:
    row = await conn.fetchrow(
        """
        INSERT INTO trips (vehicle_id, driver_id, origin, destination, cargo_weight_kg,
                          cargo_description, scheduled_departure, created_by)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        RETURNING *
        """,
        vehicle_id, driver_id, origin, destination, cargo_weight_kg,
        cargo_description, scheduled_departure, created_by
    )
    return dict(row)


async def get_trip_by_id(conn: asyncpg.Connection, trip_id: UUID) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        SELECT t.*, v.name as vehicle_name, v.license_plate as vehicle_plate,
               d.full_name as driver_name
        FROM trips t
        JOIN vehicles v ON t.vehicle_id = v.id
        JOIN drivers d ON t.driver_id = d.id
        WHERE t.id = $1
        """,
        trip_id
    )
    return dict(row) if row else None


async def get_trips(conn: asyncpg.Connection, status: Optional[str] = None,
                    vehicle_id: Optional[UUID] = None, driver_id: Optional[UUID] = None,
                    limit: int = 100, offset: int = 0) -> List[dict]:
    query = """
        SELECT t.*, v.name as vehicle_name, v.license_plate as vehicle_plate,
               d.full_name as driver_name
        FROM trips t
        JOIN vehicles v ON t.vehicle_id = v.id
        JOIN drivers d ON t.driver_id = d.id
        WHERE 1=1
    """
    params = []
    param_count = 0
    
    if status:
        param_count += 1
        query += f" AND t.status = ${param_count}"
        params.append(status)
    
    if vehicle_id:
        param_count += 1
        query += f" AND t.vehicle_id = ${param_count}"
        params.append(vehicle_id)
    
    if driver_id:
        param_count += 1
        query += f" AND t.driver_id = ${param_count}"
        params.append(driver_id)
    
    query += f" ORDER BY t.created_at DESC LIMIT ${param_count + 1} OFFSET ${param_count + 2}"
    params.extend([limit, offset])
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def count_trips(conn: asyncpg.Connection, status: Optional[str] = None,
                      vehicle_id: Optional[UUID] = None, driver_id: Optional[UUID] = None) -> int:
    query = "SELECT COUNT(*) FROM trips WHERE 1=1"
    params = []
    param_count = 0
    
    if status:
        param_count += 1
        query += f" AND status = ${param_count}"
        params.append(status)
    
    if vehicle_id:
        param_count += 1
        query += f" AND vehicle_id = ${param_count}"
        params.append(vehicle_id)
    
    if driver_id:
        param_count += 1
        query += f" AND driver_id = ${param_count}"
        params.append(driver_id)
    
    result = await conn.fetchval(query, *params)
    return result


async def update_trip(conn: asyncpg.Connection, trip_id: UUID, **kwargs) -> Optional[dict]:
    if not kwargs:
        return await get_trip_by_id(conn, trip_id)
    
    set_clauses = []
    params = []
    param_count = 0
    
    for key, value in kwargs.items():
        if value is not None:
            param_count += 1
            set_clauses.append(f"{key} = ${param_count}")
            params.append(value)
    
    if not set_clauses:
        return await get_trip_by_id(conn, trip_id)
    
    set_clauses.append("updated_at = NOW()")
    param_count += 1
    params.append(trip_id)
    
    query = f"""
        UPDATE trips SET {', '.join(set_clauses)}
        WHERE id = ${param_count}
        RETURNING *
    """
    
    row = await conn.fetchrow(query, *params)
    if row:
        return await get_trip_by_id(conn, trip_id)
    return None


async def dispatch_trip(conn: asyncpg.Connection, trip_id: UUID, 
                        start_odometer: Decimal) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        UPDATE trips SET status = 'dispatched', actual_departure = NOW(),
                        start_odometer = $1, updated_at = NOW()
        WHERE id = $2 AND status = 'draft'
        RETURNING *
        """,
        start_odometer, trip_id
    )
    if row:
        return await get_trip_by_id(conn, trip_id)
    return None


async def complete_trip(conn: asyncpg.Connection, trip_id: UUID,
                        end_odometer: Decimal, distance_km: Optional[Decimal] = None,
                        actual_arrival: Optional[datetime] = None) -> Optional[dict]:
    if actual_arrival is None:
        actual_arrival = datetime.utcnow()
    
    row = await conn.fetchrow(
        """
        UPDATE trips SET status = 'completed', end_odometer = $1, distance_km = $2,
                        actual_arrival = $3, updated_at = NOW()
        WHERE id = $4 AND status IN ('dispatched', 'in_progress')
        RETURNING *
        """,
        end_odometer, distance_km, actual_arrival, trip_id
    )
    if row:
        return await get_trip_by_id(conn, trip_id)
    return None


async def cancel_trip(conn: asyncpg.Connection, trip_id: UUID) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        UPDATE trips SET status = 'cancelled', updated_at = NOW()
        WHERE id = $1 AND status IN ('draft', 'dispatched')
        RETURNING *
        """,
        trip_id
    )
    if row:
        return await get_trip_by_id(conn, trip_id)
    return None


async def delete_trip(conn: asyncpg.Connection, trip_id: UUID) -> bool:
    result = await conn.execute(
        "DELETE FROM trips WHERE id = $1 AND status = 'draft'", 
        trip_id
    )
    return result == "DELETE 1"


async def get_trip_stats(conn: asyncpg.Connection) -> dict:
    row = await conn.fetchrow("""
        SELECT 
            COUNT(*) FILTER (WHERE status = 'draft') as pending,
            COUNT(*) FILTER (WHERE status IN ('dispatched', 'in_progress')) as active,
            COUNT(*) FILTER (WHERE status = 'completed' AND DATE(actual_arrival) = CURRENT_DATE) as completed_today
        FROM trips
    """)
    return dict(row)


async def get_driver_trips(conn: asyncpg.Connection, driver_id: UUID, 
                           limit: int = 10) -> List[dict]:
    rows = await conn.fetch(
        """
        SELECT t.*, v.name as vehicle_name, v.license_plate as vehicle_plate
        FROM trips t
        JOIN vehicles v ON t.vehicle_id = v.id
        WHERE t.driver_id = $1
        ORDER BY t.created_at DESC
        LIMIT $2
        """,
        driver_id, limit
    )
    return [dict(row) for row in rows]
