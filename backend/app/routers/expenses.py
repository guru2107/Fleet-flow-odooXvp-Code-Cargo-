from typing import Optional
from uuid import UUID
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status, Query
import asyncpg
from app.database import get_connection
from app.models.expense import ExpenseCreate, ExpenseResponse, ExpenseListResponse, VehicleCostSummary
from app.services import expense_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/expenses", tags=["Expenses"])


@router.get("", response_model=ExpenseListResponse)
async def get_expenses(
    vehicle_id: Optional[UUID] = Query(None),
    expense_type: Optional[str] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    result = await expense_service.get_expenses(
        conn, vehicle_id, expense_type, from_date, to_date, limit, offset
    )
    return result


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    expense: ExpenseCreate,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        result = await expense_service.create_expense(
            conn, expense.vehicle_id, expense.expense_type.value, expense.amount,
            expense.expense_date, expense.trip_id, expense.fuel_liters,
            expense.odometer_reading, expense.notes
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/vehicle/{vehicle_id}/summary", response_model=VehicleCostSummary)
async def get_vehicle_cost_summary(
    vehicle_id: UUID,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    try:
        return await expense_service.get_vehicle_cost_summary(conn, vehicle_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
