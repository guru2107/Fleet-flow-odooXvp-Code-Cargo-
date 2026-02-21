from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg


async def create_driver(conn: asyncpg.Connection, full_name: str, license_number: str,
                        license_category: str, license_expiry_date: date,
                        phone: Optional[str] = None, email: Optional[str] = None) -> dict:
    row = await conn.fetchrow(
        """
        INSERT INTO drivers (full_name, license_number, license_category, 
                            license_expiry_date, phone, email)
        VALUES ($1, $2, $3, $4, $5, $6)
        RETURNING *
        """,
        full_name, license_number, license_category, license_expiry_date, phone, email
    )
    return dict(row)


async def get_driver_by_id(conn: asyncpg.Connection, driver_id: UUID) -> Optional[dict]:
    row = await conn.fetchrow("SELECT * FROM drivers WHERE id = $1", driver_id)
    return dict(row) if row else None


async def get_driver_by_license(conn: asyncpg.Connection, license_number: str) -> Optional[dict]:
    row = await conn.fetchrow(
        "SELECT * FROM drivers WHERE license_number = $1", license_number
    )
    return dict(row) if row else None


async def get_drivers(conn: asyncpg.Connection, status: Optional[str] = None,
                      license_valid: Optional[bool] = None,
                      limit: int = 100, offset: int = 0) -> List[dict]:
    query = "SELECT * FROM drivers WHERE 1=1"
    params = []
    param_count = 0
    
    if status:
        param_count += 1
        query += f" AND status = ${param_count}"
        params.append(status)
    
    if license_valid is not None:
        if license_valid:
            query += " AND license_expiry_date >= CURRENT_DATE"
        else:
            query += " AND license_expiry_date < CURRENT_DATE"
    
    query += f" ORDER BY created_at DESC LIMIT ${param_count + 1} OFFSET ${param_count + 2}"
    params.extend([limit, offset])
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def count_drivers(conn: asyncpg.Connection, status: Optional[str] = None,
                        license_valid: Optional[bool] = None) -> int:
    query = "SELECT COUNT(*) FROM drivers WHERE 1=1"
    params = []
    param_count = 0
    
    if status:
        param_count += 1
        query += f" AND status = ${param_count}"
        params.append(status)
    
    if license_valid is not None:
        if license_valid:
            query += " AND license_expiry_date >= CURRENT_DATE"
        else:
            query += " AND license_expiry_date < CURRENT_DATE"
    
    result = await conn.fetchval(query, *params)
    return result


async def update_driver(conn: asyncpg.Connection, driver_id: UUID, **kwargs) -> Optional[dict]:
    if not kwargs:
        return await get_driver_by_id(conn, driver_id)
    
    set_clauses = []
    params = []
    param_count = 0
    
    for key, value in kwargs.items():
        if value is not None:
            param_count += 1
            set_clauses.append(f"{key} = ${param_count}")
            params.append(value)
    
    if not set_clauses:
        return await get_driver_by_id(conn, driver_id)
    
    set_clauses.append("updated_at = NOW()")
    param_count += 1
    params.append(driver_id)
    
    query = f"""
        UPDATE drivers SET {', '.join(set_clauses)}
        WHERE id = ${param_count}
        RETURNING *
    """
    
    row = await conn.fetchrow(query, *params)
    return dict(row) if row else None


async def update_driver_status(conn: asyncpg.Connection, driver_id: UUID, 
                                status: str) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        UPDATE drivers SET status = $1, updated_at = NOW()
        WHERE id = $2
        RETURNING *
        """,
        status, driver_id
    )
    return dict(row) if row else None


async def increment_driver_trips(conn: asyncpg.Connection, driver_id: UUID, 
                                  completed: bool = False) -> Optional[dict]:
    if completed:
        row = await conn.fetchrow(
            """
            UPDATE drivers SET total_trips = total_trips + 1, 
                              completed_trips = completed_trips + 1,
                              updated_at = NOW()
            WHERE id = $1
            RETURNING *
            """,
            driver_id
        )
    else:
        row = await conn.fetchrow(
            """
            UPDATE drivers SET total_trips = total_trips + 1, updated_at = NOW()
            WHERE id = $1
            RETURNING *
            """,
            driver_id
        )
    return dict(row) if row else None


async def delete_driver(conn: asyncpg.Connection, driver_id: UUID) -> bool:
    result = await conn.execute("DELETE FROM drivers WHERE id = $1", driver_id)
    return result == "DELETE 1"


async def get_expiring_licenses(conn: asyncpg.Connection, days: int = 30) -> List[dict]:
    rows = await conn.fetch(
        """
        SELECT * FROM drivers 
        WHERE license_expiry_date <= CURRENT_DATE + INTERVAL '1 day' * $1
        AND license_expiry_date >= CURRENT_DATE
        ORDER BY license_expiry_date ASC
        """,
        days
    )
    return [dict(row) for row in rows]


async def get_expired_licenses(conn: asyncpg.Connection) -> List[dict]:
    rows = await conn.fetch(
        """
        SELECT * FROM drivers 
        WHERE license_expiry_date < CURRENT_DATE
        ORDER BY license_expiry_date DESC
        """
    )
    return [dict(row) for row in rows]


async def get_driver_stats(conn: asyncpg.Connection) -> dict:
    row = await conn.fetchrow("""
        SELECT 
            COUNT(*) as total,
            COUNT(*) FILTER (WHERE status IN ('on_duty', 'off_duty')) as available,
            COUNT(*) FILTER (WHERE status = 'on_trip') as on_trip,
            COUNT(*) FILTER (WHERE status = 'suspended') as suspended,
            COUNT(*) FILTER (WHERE license_expiry_date < CURRENT_DATE) as expired_license
        FROM drivers
    """)
    return dict(row)
