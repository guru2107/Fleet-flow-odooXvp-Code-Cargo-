from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg
from app.repositories import expense_repository, vehicle_repository


async def create_expense(conn: asyncpg.Connection, vehicle_id: UUID,
                          expense_type: str, amount: Decimal, expense_date: date,
                          trip_id: Optional[UUID] = None,
                          fuel_liters: Optional[Decimal] = None,
                          odometer_reading: Optional[Decimal] = None,
                          notes: Optional[str] = None) -> dict:
    # Validate vehicle exists
    vehicle = await vehicle_repository.get_vehicle_by_id(conn, vehicle_id)
    if not vehicle:
        raise ValueError(f"Vehicle {vehicle_id} not found")
    
    expense = await expense_repository.create_expense(
        conn, vehicle_id, expense_type, amount, expense_date,
        trip_id, fuel_liters, odometer_reading, notes
    )
    
    # Update vehicle odometer if provided
    if odometer_reading and odometer_reading > vehicle["odometer_km"]:
        await vehicle_repository.update_vehicle(conn, vehicle_id, odometer_km=odometer_reading)
    
    return await expense_repository.get_expense_by_id(conn, expense["id"])


async def get_expenses(conn: asyncpg.Connection, vehicle_id: Optional[UUID] = None,
                        expense_type: Optional[str] = None,
                        from_date: Optional[date] = None,
                        to_date: Optional[date] = None,
                        limit: int = 100, offset: int = 0) -> dict:
    expenses = await expense_repository.get_expenses(
        conn, vehicle_id, expense_type, from_date, to_date, limit, offset
    )
    total = await expense_repository.count_expenses(conn, vehicle_id, expense_type, from_date, to_date)
    return {"expenses": expenses, "total": total}


async def get_vehicle_cost_summary(conn: asyncpg.Connection, vehicle_id: UUID) -> dict:
    summary = await expense_repository.get_vehicle_cost_summary(conn, vehicle_id)
    if not summary:
        raise ValueError(f"Vehicle {vehicle_id} not found")
    
    # Calculate derived values
    total_fuel_cost = Decimal(str(summary.get("total_fuel_cost", 0)))
    total_maintenance_cost = Decimal(str(summary.get("total_maintenance_cost", 0)))
    total_other_costs = Decimal(str(summary.get("total_other_costs", 0)))
    total_distance_km = Decimal(str(summary.get("total_distance_km", 0)))
    total_fuel_liters = Decimal(str(summary.get("total_fuel_liters", 0)))
    
    total_operational_cost = total_fuel_cost + total_maintenance_cost + total_other_costs
    
    # Calculate fuel efficiency (km per liter)
    fuel_efficiency_kmpl = None
    if total_fuel_liters > 0:
        fuel_efficiency_kmpl = total_distance_km / total_fuel_liters
    
    # Calculate cost per km
    cost_per_km = None
    if total_distance_km > 0:
        cost_per_km = total_operational_cost / total_distance_km
    
    return {
        "vehicle_id": summary["vehicle_id"],
        "vehicle_name": summary["vehicle_name"],
        "vehicle_plate": summary["vehicle_plate"],
        "total_fuel_cost": total_fuel_cost,
        "total_fuel_liters": total_fuel_liters,
        "total_maintenance_cost": total_maintenance_cost,
        "total_other_costs": total_other_costs,
        "total_operational_cost": total_operational_cost,
        "total_distance_km": total_distance_km,
        "fuel_efficiency_kmpl": fuel_efficiency_kmpl,
        "cost_per_km": cost_per_km
    }
