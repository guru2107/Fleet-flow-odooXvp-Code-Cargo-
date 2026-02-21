from typing import Optional, List
from uuid import UUID
from datetime import date
from decimal import Decimal
import asyncpg
from app.repositories import (
    vehicle_repository, driver_repository, trip_repository,
    maintenance_repository, expense_repository
)


async def get_dashboard_kpis(conn: asyncpg.Connection) -> dict:
    # Get vehicle stats
    vehicle_stats = await vehicle_repository.get_vehicle_stats(conn)
    
    # Get driver stats
    driver_stats = await driver_repository.get_driver_stats(conn)
    
    # Get trip stats
    trip_stats = await trip_repository.get_trip_stats(conn)
    
    # Get maintenance alerts (upcoming in 7 days)
    upcoming_maintenance = await maintenance_repository.get_upcoming_maintenance(conn, days=7)
    overdue_maintenance = await maintenance_repository.get_overdue_maintenance(conn)
    
    # Get license expiry alerts (expiring in 30 days)
    expiring_licenses = await driver_repository.get_expiring_licenses(conn, days=30)
    expired_licenses = await driver_repository.get_expired_licenses(conn)
    
    # Calculate utilization rate
    total_vehicles = vehicle_stats["total"]
    on_trip_vehicles = vehicle_stats["on_trip"]
    utilization_rate = 0.0
    if total_vehicles > 0:
        utilization_rate = (on_trip_vehicles / total_vehicles) * 100
    
    return {
        "total_vehicles": total_vehicles,
        "available_vehicles": vehicle_stats["available"],
        "on_trip_vehicles": on_trip_vehicles,
        "in_shop_vehicles": vehicle_stats["in_shop"],
        "out_of_service_vehicles": vehicle_stats["out_of_service"],
        "utilization_rate": round(utilization_rate, 2),
        "total_drivers": driver_stats["total"],
        "available_drivers": driver_stats["available"],
        "on_trip_drivers": driver_stats["on_trip"],
        "pending_trips": trip_stats["pending"],
        "active_trips": trip_stats["active"],
        "completed_trips_today": trip_stats["completed_today"],
        "maintenance_alerts": len(upcoming_maintenance) + len(overdue_maintenance),
        "license_expiry_alerts": len(expiring_licenses) + len(expired_licenses)
    }


async def get_alerts(conn: asyncpg.Connection) -> List[dict]:
    alerts = []
    
    # Maintenance alerts
    overdue = await maintenance_repository.get_overdue_maintenance(conn)
    for m in overdue:
        alerts.append({
            "type": "maintenance_overdue",
            "severity": "high",
            "entity_id": m["vehicle_id"],
            "entity_name": f"{m['vehicle_name']} ({m['vehicle_plate']})",
            "message": f"Maintenance overdue by {m['days_overdue']} days",
            "date": m["next_service_date"]
        })
    
    upcoming = await maintenance_repository.get_upcoming_maintenance(conn, days=7)
    for m in upcoming:
        alerts.append({
            "type": "maintenance_due",
            "severity": "medium",
            "entity_id": m["vehicle_id"],
            "entity_name": f"{m['vehicle_name']} ({m['vehicle_plate']})",
            "message": f"Maintenance due in {m['days_until']} days",
            "date": m["next_service_date"]
        })
    
    # License expiry alerts
    expired = await driver_repository.get_expired_licenses(conn)
    for d in expired:
        alerts.append({
            "type": "license_expired",
            "severity": "high",
            "entity_id": d["id"],
            "entity_name": d["full_name"],
            "message": "Driver's license has expired",
            "date": d["license_expiry_date"]
        })
    
    expiring = await driver_repository.get_expiring_licenses(conn, days=30)
    for d in expiring:
        days_until = (d["license_expiry_date"] - date.today()).days
        alerts.append({
            "type": "license_expiring",
            "severity": "medium" if days_until > 7 else "high",
            "entity_id": d["id"],
            "entity_name": d["full_name"],
            "message": f"License expiring in {days_until} days",
            "date": d["license_expiry_date"]
        })
    
    # Sort by severity
    severity_order = {"high": 0, "medium": 1, "low": 2}
    alerts.sort(key=lambda x: severity_order.get(x["severity"], 99))
    
    return alerts


async def get_fuel_efficiency(conn: asyncpg.Connection, 
                               vehicle_id: Optional[UUID] = None,
                               from_date: Optional[date] = None,
                               to_date: Optional[date] = None) -> List[dict]:
    summaries = await expense_repository.get_all_vehicles_cost_summary(conn, from_date, to_date)
    
    results = []
    for s in summaries:
        if vehicle_id and s["vehicle_id"] != vehicle_id:
            continue
        
        total_distance = Decimal(str(s.get("total_distance_km", 0)))
        total_fuel = Decimal(str(s.get("total_fuel_liters", 0)))
        
        efficiency = None
        if total_fuel > 0:
            efficiency = total_distance / total_fuel
        
        results.append({
            "vehicle_id": s["vehicle_id"],
            "vehicle_name": s["vehicle_name"],
            "vehicle_plate": s["vehicle_plate"],
            "total_distance_km": total_distance,
            "total_fuel_liters": total_fuel,
            "efficiency_kmpl": efficiency
        })
    
    return results


async def get_vehicle_roi(conn: asyncpg.Connection, 
                           vehicle_id: Optional[UUID] = None) -> List[dict]:
    summaries = await expense_repository.get_all_vehicles_cost_summary(conn)
    
    results = []
    for s in summaries:
        if vehicle_id and s["vehicle_id"] != vehicle_id:
            continue
        
        purchase_cost = Decimal(str(s.get("purchase_cost", 0) or 0))
        total_fuel_cost = Decimal(str(s.get("total_fuel_cost", 0)))
        total_maintenance_cost = Decimal(str(s.get("total_maintenance_cost", 0)))
        total_other_costs = Decimal(str(s.get("total_other_costs", 0)))
        
        total_expenses = total_fuel_cost + total_maintenance_cost + total_other_costs
        
        # For ROI calculation, we'd need revenue data
        # For now, we'll calculate cost-based metrics
        total_revenue = Decimal("0")  # Placeholder - would need revenue tracking
        net_profit = total_revenue - total_expenses
        
        roi_percentage = None
        if purchase_cost > 0:
            roi_percentage = (net_profit / purchase_cost) * 100
        
        results.append({
            "vehicle_id": s["vehicle_id"],
            "vehicle_name": s["vehicle_name"],
            "vehicle_plate": s["vehicle_plate"],
            "purchase_cost": purchase_cost,
            "total_revenue": total_revenue,
            "total_fuel_cost": total_fuel_cost,
            "total_maintenance_cost": total_maintenance_cost,
            "total_expenses": total_expenses,
            "net_profit": net_profit,
            "roi_percentage": roi_percentage
        })
    
    return results
