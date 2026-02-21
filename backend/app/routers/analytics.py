from typing import Optional
from uuid import UUID
from datetime import date
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
import asyncpg
from app.database import get_connection
from app.models.analytics import ExportRequest
from app.services import analytics_service
from app.utils.exports import generate_csv, generate_pdf
from app.dependencies import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/fuel-efficiency")
async def get_fuel_efficiency(
    vehicle_id: Optional[UUID] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    return await analytics_service.get_fuel_efficiency(conn, vehicle_id, from_date, to_date)


@router.get("/vehicle-roi")
async def get_vehicle_roi(
    vehicle_id: Optional[UUID] = Query(None),
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    return await analytics_service.get_vehicle_roi(conn, vehicle_id)


@router.post("/export")
async def export_report(
    request: ExportRequest,
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    # Get data based on report type
    if request.report_type == "fuel_efficiency":
        data = await analytics_service.get_fuel_efficiency(
            conn, request.vehicle_id, request.from_date, request.to_date
        )
        title = "Fuel Efficiency Report"
    elif request.report_type == "vehicle_roi":
        data = await analytics_service.get_vehicle_roi(conn, request.vehicle_id)
        title = "Vehicle ROI Report"
    else:
        data = []
        title = "Report"
    
    # Convert to serializable format
    serialized_data = []
    for item in data:
        row = {}
        for key, value in item.items():
            if hasattr(value, '__str__'):
                row[key] = str(value)
            else:
                row[key] = value
        serialized_data.append(row)
    
    # Generate export
    if request.format == "csv":
        output = generate_csv(serialized_data, f"{request.report_type}.csv")
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={request.report_type}.csv"}
        )
    else:
        output = generate_pdf(serialized_data, title)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={request.report_type}.pdf"}
        )
