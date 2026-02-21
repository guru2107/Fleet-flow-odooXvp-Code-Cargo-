from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg


async def create_expense(conn: asyncpg.Connection, vehicle_id: UUID,
                          expense_type: str, amount: Decimal, expense_date: date,
                          trip_id: Optional[UUID] = None,
                          fuel_liters: Optional[Decimal] = None,
                          odometer_reading: Optional[Decimal] = None,
                          notes: Optional[str] = None) -> dict:
    row = await conn.fetchrow(
        """
        INSERT INTO expenses (vehicle_id, trip_id, expense_type, amount, fuel_liters,
                             odometer_reading, expense_date, notes)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        RETURNING *
        """,
        vehicle_id, trip_id, expense_type, amount, fuel_liters,
        odometer_reading, expense_date, notes
    )
    return dict(row)


async def get_expense_by_id(conn: asyncpg.Connection, expense_id: UUID) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        SELECT e.*, v.name as vehicle_name, v.license_plate as vehicle_plate
        FROM expenses e
        JOIN vehicles v ON e.vehicle_id = v.id
        WHERE e.id = $1
        """,
        expense_id
    )
    return dict(row) if row else None


async def get_expenses(conn: asyncpg.Connection, vehicle_id: Optional[UUID] = None,
                        expense_type: Optional[str] = None,
                        from_date: Optional[date] = None,
                        to_date: Optional[date] = None,
                        limit: int = 100, offset: int = 0) -> List[dict]:
    query = """
        SELECT e.*, v.name as vehicle_name, v.license_plate as vehicle_plate
        FROM expenses e
        JOIN vehicles v ON e.vehicle_id = v.id
        WHERE 1=1
    """
    params = []
    param_count = 0
    
    if vehicle_id:
        param_count += 1
        query += f" AND e.vehicle_id = ${param_count}"
        params.append(vehicle_id)
    
    if expense_type:
        param_count += 1
        query += f" AND e.expense_type = ${param_count}"
        params.append(expense_type)
    
    if from_date:
        param_count += 1
        query += f" AND e.expense_date >= ${param_count}"
        params.append(from_date)
    
    if to_date:
        param_count += 1
        query += f" AND e.expense_date <= ${param_count}"
        params.append(to_date)
    
    query += f" ORDER BY e.expense_date DESC LIMIT ${param_count + 1} OFFSET ${param_count + 2}"
    params.extend([limit, offset])
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def count_expenses(conn: asyncpg.Connection, vehicle_id: Optional[UUID] = None,
                          expense_type: Optional[str] = None,
                          from_date: Optional[date] = None,
                          to_date: Optional[date] = None) -> int:
    query = "SELECT COUNT(*) FROM expenses WHERE 1=1"
    params = []
    param_count = 0
    
    if vehicle_id:
        param_count += 1
        query += f" AND vehicle_id = ${param_count}"
        params.append(vehicle_id)
    
    if expense_type:
        param_count += 1
        query += f" AND expense_type = ${param_count}"
        params.append(expense_type)
    
    if from_date:
        param_count += 1
        query += f" AND expense_date >= ${param_count}"
        params.append(from_date)
    
    if to_date:
        param_count += 1
        query += f" AND expense_date <= ${param_count}"
        params.append(to_date)
    
    result = await conn.fetchval(query, *params)
    return result


async def get_vehicle_cost_summary(conn: asyncpg.Connection, vehicle_id: UUID) -> dict:
    row = await conn.fetchrow(
        """
        SELECT 
            v.id as vehicle_id,
            v.name as vehicle_name,
            v.license_plate as vehicle_plate,
            COALESCE(SUM(e.amount) FILTER (WHERE e.expense_type = 'fuel'), 0) as total_fuel_cost,
            COALESCE(SUM(e.fuel_liters) FILTER (WHERE e.expense_type = 'fuel'), 0) as total_fuel_liters,
            COALESCE(SUM(m.cost), 0) as total_maintenance_cost,
            COALESCE(SUM(e.amount) FILTER (WHERE e.expense_type NOT IN ('fuel')), 0) as total_other_costs,
            COALESCE(SUM(t.distance_km), 0) as total_distance_km
        FROM vehicles v
        LEFT JOIN expenses e ON v.id = e.vehicle_id
        LEFT JOIN maintenance_logs m ON v.id = m.vehicle_id
        LEFT JOIN trips t ON v.id = t.vehicle_id AND t.status = 'completed'
        WHERE v.id = $1
        GROUP BY v.id, v.name, v.license_plate
        """,
        vehicle_id
    )
    return dict(row) if row else {}


async def get_all_vehicles_cost_summary(conn: asyncpg.Connection,
                                         from_date: Optional[date] = None,
                                         to_date: Optional[date] = None) -> List[dict]:
    query = """
        SELECT 
            v.id as vehicle_id,
            v.name as vehicle_name,
            v.license_plate as vehicle_plate,
            v.purchase_cost,
            COALESCE(SUM(e.amount) FILTER (WHERE e.expense_type = 'fuel'), 0) as total_fuel_cost,
            COALESCE(SUM(e.fuel_liters), 0) as total_fuel_liters,
            COALESCE((SELECT SUM(cost) FROM maintenance_logs WHERE vehicle_id = v.id), 0) as total_maintenance_cost,
            COALESCE(SUM(e.amount) FILTER (WHERE e.expense_type NOT IN ('fuel')), 0) as total_other_costs,
            COALESCE((SELECT SUM(distance_km) FROM trips WHERE vehicle_id = v.id AND status = 'completed'), 0) as total_distance_km
        FROM vehicles v
        LEFT JOIN expenses e ON v.id = e.vehicle_id
    """
    params = []
    param_count = 0
    
    where_clauses = []
    if from_date:
        param_count += 1
        where_clauses.append(f"(e.expense_date IS NULL OR e.expense_date >= ${param_count})")
        params.append(from_date)
    
    if to_date:
        param_count += 1
        where_clauses.append(f"(e.expense_date IS NULL OR e.expense_date <= ${param_count})")
        params.append(to_date)
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += " GROUP BY v.id, v.name, v.license_plate, v.purchase_cost ORDER BY v.name"
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]
