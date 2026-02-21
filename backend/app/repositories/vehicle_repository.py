from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg


async def create_vehicle(conn: asyncpg.Connection, name: str, license_plate: str,
                         vehicle_type: str, max_capacity_kg: Decimal,
                         odometer_km: Decimal = Decimal("0"),
                         region: Optional[str] = None,
                         purchase_date: Optional[date] = None,
                         purchase_cost: Optional[Decimal] = None) -> dict:
    row = await conn.fetchrow(
        """
        INSERT INTO vehicles (name, license_plate, vehicle_type, max_capacity_kg, 
                             odometer_km, region, purchase_date, purchase_cost)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        RETURNING *
        """,
        name, license_plate, vehicle_type, max_capacity_kg,
        odometer_km, region, purchase_date, purchase_cost
    )
    return dict(row)


async def get_vehicle_by_id(conn: asyncpg.Connection, vehicle_id: UUID) -> Optional[dict]:
    row = await conn.fetchrow("SELECT * FROM vehicles WHERE id = $1", vehicle_id)
    return dict(row) if row else None


async def get_vehicle_by_plate(conn: asyncpg.Connection, license_plate: str) -> Optional[dict]:
    row = await conn.fetchrow(
        "SELECT * FROM vehicles WHERE license_plate = $1", license_plate
    )
    return dict(row) if row else None


async def get_vehicles(conn: asyncpg.Connection, status: Optional[str] = None,
                       vehicle_type: Optional[str] = None,
                       region: Optional[str] = None,
                       limit: int = 100, offset: int = 0) -> List[dict]:
    query = "SELECT * FROM vehicles WHERE 1=1"
    params = []
    param_count = 0
    
    if status:
        param_count += 1
        query += f" AND status = ${param_count}"
        params.append(status)
    
    if vehicle_type:
        param_count += 1
        query += f" AND vehicle_type = ${param_count}"
        params.append(vehicle_type)
    
    if region:
        param_count += 1
        query += f" AND region = ${param_count}"
        params.append(region)
    
    query += f" ORDER BY created_at DESC LIMIT ${param_count + 1} OFFSET ${param_count + 2}"
    params.extend([limit, offset])
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def count_vehicles(conn: asyncpg.Connection, status: Optional[str] = None,
                         vehicle_type: Optional[str] = None,
                         region: Optional[str] = None) -> int:
    query = "SELECT COUNT(*) FROM vehicles WHERE 1=1"
    params = []
    param_count = 0
    
    if status:
        param_count += 1
        query += f" AND status = ${param_count}"
        params.append(status)
    
    if vehicle_type:
        param_count += 1
        query += f" AND vehicle_type = ${param_count}"
        params.append(vehicle_type)
    
    if region:
        param_count += 1
        query += f" AND region = ${param_count}"
        params.append(region)
    
    result = await conn.fetchval(query, *params)
    return result


async def update_vehicle(conn: asyncpg.Connection, vehicle_id: UUID, **kwargs) -> Optional[dict]:
    if not kwargs:
        return await get_vehicle_by_id(conn, vehicle_id)
    
    set_clauses = []
    params = []
    param_count = 0
    
    for key, value in kwargs.items():
        if value is not None:
            param_count += 1
            set_clauses.append(f"{key} = ${param_count}")
            params.append(value)
    
    if not set_clauses:
        return await get_vehicle_by_id(conn, vehicle_id)
    
    param_count += 1
    set_clauses.append(f"updated_at = NOW()")
    params.append(vehicle_id)
    
    query = f"""
        UPDATE vehicles SET {', '.join(set_clauses)}
        WHERE id = ${param_count}
        RETURNING *
    """
    
    row = await conn.fetchrow(query, *params)
    return dict(row) if row else None


async def update_vehicle_status(conn: asyncpg.Connection, vehicle_id: UUID, 
                                 status: str) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        UPDATE vehicles SET status = $1, updated_at = NOW()
        WHERE id = $2
        RETURNING *
        """,
        status, vehicle_id
    )
    return dict(row) if row else None


async def delete_vehicle(conn: asyncpg.Connection, vehicle_id: UUID) -> bool:
    result = await conn.execute("DELETE FROM vehicles WHERE id = $1", vehicle_id)
    return result == "DELETE 1"


async def get_vehicle_stats(conn: asyncpg.Connection) -> dict:
    row = await conn.fetchrow("""
        SELECT 
            COUNT(*) as total,
            COUNT(*) FILTER (WHERE status = 'available') as available,
            COUNT(*) FILTER (WHERE status = 'on_trip') as on_trip,
            COUNT(*) FILTER (WHERE status = 'in_shop') as in_shop,
            COUNT(*) FILTER (WHERE status = 'out_of_service') as out_of_service
        FROM vehicles
    """)
    return dict(row)
