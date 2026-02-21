from typing import Optional
from uuid import UUID
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg
from app.database import get_connection
from app.models.maintenance import MaintenanceCreate, MaintenanceResponse, MaintenanceListResponse
from app.services import maintenance_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/maintenance", tags=["Maintenance"])


@router.get("", response_model=MaintenanceListResponse)
async def get_maintenance_logs(
    vehicle_id: Optional[UUID] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    result = await maintenance_service.get_maintenance_logs(
        conn, vehicle_id, from_date, to_date, limit, offset
    )
    return result


@router.post("", response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED)
async def create_maintenance(
    maintenance: MaintenanceCreate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        result = await maintenance_service.create_maintenance(
            conn, maintenance.vehicle_id, maintenance.service_type.value,
            maintenance.description, maintenance.service_date, maintenance.cost,
            maintenance.odometer_at_service, maintenance.performed_by,
            maintenance.next_service_date
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/upcoming")
async def get_upcoming_maintenance(
    days: int = Query(30, ge=1, le=365),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    return await maintenance_service.get_upcoming_maintenance(conn, days)


@router.get("/{maintenance_id}", response_model=MaintenanceResponse)
async def get_maintenance(
    maintenance_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await maintenance_service.get_maintenance(conn, maintenance_id)
    except maintenance_service.MaintenanceNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
