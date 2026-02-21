from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg
from app.database import get_connection
from app.models.vehicle import (
    VehicleCreate, VehicleUpdate, VehicleResponse, 
    VehicleListResponse, VehicleStatusUpdate
)
from app.services import vehicle_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("", response_model=VehicleListResponse)
async def get_vehicles(
    status: Optional[str] = Query(None),
    vehicle_type: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    result = await vehicle_service.get_vehicles(conn, status, vehicle_type, region, limit, offset)
    return result


@router.post("", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
async def create_vehicle(
    vehicle: VehicleCreate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        result = await vehicle_service.create_vehicle(
            conn, vehicle.name, vehicle.license_plate, vehicle.vehicle_type.value,
            vehicle.max_capacity_kg, vehicle.odometer_km, vehicle.region,
            vehicle.purchase_date, vehicle.purchase_cost
        )
        return result
    except vehicle_service.VehiclePlateExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(
    vehicle_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await vehicle_service.get_vehicle(conn, vehicle_id)
    except vehicle_service.VehicleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: UUID,
    vehicle: VehicleUpdate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        update_data = vehicle.model_dump(exclude_unset=True)
        if "vehicle_type" in update_data and update_data["vehicle_type"]:
            update_data["vehicle_type"] = update_data["vehicle_type"].value
        return await vehicle_service.update_vehicle(conn, vehicle_id, **update_data)
    except vehicle_service.VehicleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.patch("/{vehicle_id}/status", response_model=VehicleResponse)
async def update_vehicle_status(
    vehicle_id: UUID,
    status_update: VehicleStatusUpdate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await vehicle_service.update_vehicle_status(conn, vehicle_id, status_update.status.value)
    except vehicle_service.VehicleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except vehicle_service.VehicleStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vehicle(
    vehicle_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        await vehicle_service.delete_vehicle(conn, vehicle_id)
    except vehicle_service.VehicleNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except vehicle_service.VehicleStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
