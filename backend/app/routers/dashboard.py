from fastapi import APIRouter, Depends
import asyncpg
from app.database import get_connection
from app.models.analytics import DashboardKPIs, AlertsResponse
from app.services import analytics_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/kpis", response_model=DashboardKPIs)
async def get_kpis(
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    return await analytics_service.get_dashboard_kpis(conn)


@router.get("/alerts", response_model=AlertsResponse)
async def get_alerts(
    conn: asyncpg.Connection = Depends(get_connection),
    current_user: dict = Depends(get_current_user)
):
    alerts = await analytics_service.get_alerts(conn)
    return {"alerts": alerts, "total": len(alerts)}
