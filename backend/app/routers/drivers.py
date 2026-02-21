from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg
from app.database import get_connection
from app.models.driver import (
    DriverCreate, DriverUpdate, DriverResponse, 
    DriverListResponse, DriverPerformance
)
from app.services import driver_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/drivers", tags=["Drivers"])


@router.get("", response_model=DriverListResponse)
async def get_drivers(
    status: Optional[str] = Query(None),
    license_valid: Optional[bool] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    result = await driver_service.get_drivers(conn, status, license_valid, limit, offset)
    return result


@router.post("", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
async def create_driver(
    driver: DriverCreate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        result = await driver_service.create_driver(
            conn, driver.full_name, driver.license_number, driver.license_category.value,
            driver.license_expiry_date, driver.phone, driver.email
        )
        return result
    except driver_service.DriverLicenseExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/expiring-licenses")
async def get_expiring_licenses(
    days: int = Query(30, ge=1, le=365),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    return await driver_service.get_expiring_licenses(conn, days)


@router.get("/{driver_id}", response_model=DriverResponse)
async def get_driver(
    driver_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await driver_service.get_driver(conn, driver_id)
    except driver_service.DriverNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{driver_id}", response_model=DriverResponse)
async def update_driver(
    driver_id: UUID,
    driver: DriverUpdate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        update_data = driver.model_dump(exclude_unset=True)
        if "license_category" in update_data and update_data["license_category"]:
            update_data["license_category"] = update_data["license_category"].value
        if "status" in update_data and update_data["status"]:
            update_data["status"] = update_data["status"].value
        return await driver_service.update_driver(conn, driver_id, **update_data)
    except driver_service.DriverNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{driver_id}/performance", response_model=DriverPerformance)
async def get_driver_performance(
    driver_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await driver_service.get_driver_performance(conn, driver_id)
    except driver_service.DriverNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{driver_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_driver(
    driver_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        await driver_service.delete_driver(conn, driver_id)
    except driver_service.DriverNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except driver_service.DriverStatusError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
