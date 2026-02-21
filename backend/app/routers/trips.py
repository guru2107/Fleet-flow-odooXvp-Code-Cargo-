from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg
from app.database import get_connection
from app.models.trip import (
    TripCreate, TripUpdate, TripResponse, 
    TripListResponse, TripComplete
)
from app.services import trip_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/trips", tags=["Trips"])


@router.get("", response_model=TripListResponse)
async def get_trips(
    status: Optional[str] = Query(None),
    vehicle_id: Optional[UUID] = Query(None),
    driver_id: Optional[UUID] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    result = await trip_service.get_trips(conn, status, vehicle_id, driver_id, limit, offset)
    return result


@router.post("", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
async def create_trip(
    trip: TripCreate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        result = await trip_service.create_trip(
            conn, trip.vehicle_id, trip.driver_id, trip.origin, trip.destination,
            trip.cargo_weight_kg, trip.cargo_description, trip.scheduled_departure,
            current_user["id"]
        )
        return result
    except trip_service.TripValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{trip_id}", response_model=TripResponse)
async def get_trip(
    trip_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await trip_service.get_trip(conn, trip_id)
    except trip_service.TripNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{trip_id}", response_model=TripResponse)
async def update_trip(
    trip_id: UUID,
    trip: TripUpdate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        update_data = trip.model_dump(exclude_unset=True)
        return await trip_service.update_trip(conn, trip_id, **update_data)
    except trip_service.TripNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except trip_service.TripStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except trip_service.TripValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{trip_id}/dispatch", response_model=TripResponse)
async def dispatch_trip(
    trip_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await trip_service.dispatch_trip(conn, trip_id)
    except trip_service.TripNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except trip_service.TripStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except trip_service.TripValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{trip_id}/complete", response_model=TripResponse)
async def complete_trip(
    trip_id: UUID,
    data: TripComplete,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await trip_service.complete_trip(
            conn, trip_id, data.end_odometer, data.distance_km, data.actual_arrival
        )
    except trip_service.TripNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except trip_service.TripStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{trip_id}/cancel", response_model=TripResponse)
async def cancel_trip(
    trip_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await trip_service.cancel_trip(conn, trip_id)
    except trip_service.TripNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except trip_service.TripStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip(
    trip_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        await trip_service.delete_trip(conn, trip_id)
    except trip_service.TripNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except trip_service.TripStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
