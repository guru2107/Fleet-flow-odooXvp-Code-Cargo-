from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg


async def create_maintenance(conn: asyncpg.Connection, vehicle_id: UUID,
                              service_type: str, description: str,
                              service_date: date, cost: Optional[Decimal] = None,
                              odometer_at_service: Optional[Decimal] = None,
                              performed_by: Optional[str] = None,
                              next_service_date: Optional[date] = None) -> dict:
    row = await conn.fetchrow(
        """
        INSERT INTO maintenance_logs (vehicle_id, service_type, description, cost,
                                      service_date, odometer_at_service, performed_by,
                                      next_service_date)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        RETURNING *
        """,
        vehicle_id, service_type, description, cost, service_date,
        odometer_at_service, performed_by, next_service_date
    )
    return dict(row)


async def get_maintenance_by_id(conn: asyncpg.Connection, maintenance_id: UUID) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        SELECT m.*, v.name as vehicle_name, v.license_plate as vehicle_plate
        FROM maintenance_logs m
        JOIN vehicles v ON m.vehicle_id = v.id
        WHERE m.id = $1
        """,
        maintenance_id
    )
    return dict(row) if row else None


async def get_maintenance_logs(conn: asyncpg.Connection, vehicle_id: Optional[UUID] = None,
                                from_date: Optional[date] = None,
                                to_date: Optional[date] = None,
                                limit: int = 100, offset: int = 0) -> List[dict]:
    query = """
        SELECT m.*, v.name as vehicle_name, v.license_plate as vehicle_plate
        FROM maintenance_logs m
        JOIN vehicles v ON m.vehicle_id = v.id
        WHERE 1=1
    """
    params = []
    param_count = 0
    
    if vehicle_id:
        param_count += 1
        query += f" AND m.vehicle_id = ${param_count}"
        params.append(vehicle_id)
    
    if from_date:
        param_count += 1
        query += f" AND m.service_date >= ${param_count}"
        params.append(from_date)
    
    if to_date:
        param_count += 1
        query += f" AND m.service_date <= ${param_count}"
        params.append(to_date)
    
    query += f" ORDER BY m.service_date DESC LIMIT ${param_count + 1} OFFSET ${param_count + 2}"
    params.extend([limit, offset])
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def count_maintenance(conn: asyncpg.Connection, vehicle_id: Optional[UUID] = None,
                             from_date: Optional[date] = None,
                             to_date: Optional[date] = None) -> int:
    query = "SELECT COUNT(*) FROM maintenance_logs WHERE 1=1"
    params = []
    param_count = 0
    
    if vehicle_id:
        param_count += 1
        query += f" AND vehicle_id = ${param_count}"
        params.append(vehicle_id)
    
    if from_date:
        param_count += 1
        query += f" AND service_date >= ${param_count}"
        params.append(from_date)
    
    if to_date:
        param_count += 1
        query += f" AND service_date <= ${param_count}"
        params.append(to_date)
    
    result = await conn.fetchval(query, *params)
    return result


async def get_upcoming_maintenance(conn: asyncpg.Connection, days: int = 30) -> List[dict]:
    rows = await conn.fetch(
        """
        SELECT DISTINCT ON (m.vehicle_id) 
            m.vehicle_id, v.name as vehicle_name, v.license_plate as vehicle_plate,
            m.next_service_date, 
            (m.next_service_date - CURRENT_DATE) as days_until
        FROM maintenance_logs m
        JOIN vehicles v ON m.vehicle_id = v.id
        WHERE m.next_service_date IS NOT NULL
        AND m.next_service_date <= CURRENT_DATE + INTERVAL '1 day' * $1
        AND m.next_service_date >= CURRENT_DATE
        ORDER BY m.vehicle_id, m.next_service_date ASC
        """,
        days
    )
    return [dict(row) for row in rows]


async def get_overdue_maintenance(conn: asyncpg.Connection) -> List[dict]:
    rows = await conn.fetch(
        """
        SELECT DISTINCT ON (m.vehicle_id)
            m.vehicle_id, v.name as vehicle_name, v.license_plate as vehicle_plate,
            m.next_service_date,
            (CURRENT_DATE - m.next_service_date) as days_overdue
        FROM maintenance_logs m
        JOIN vehicles v ON m.vehicle_id = v.id
        WHERE m.next_service_date IS NOT NULL
        AND m.next_service_date < CURRENT_DATE
        ORDER BY m.vehicle_id, m.next_service_date DESC
        """
    )
    return [dict(row) for row in rows]


async def get_vehicle_maintenance_cost(conn: asyncpg.Connection, 
                                        vehicle_id: UUID) -> Decimal:
    result = await conn.fetchval(
        "SELECT COALESCE(SUM(cost), 0) FROM maintenance_logs WHERE vehicle_id = $1",
        vehicle_id
    )
    return result
