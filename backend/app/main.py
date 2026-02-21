from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import get_pool, close_pool, init_db
from app.routers import auth, vehicles, drivers, trips, maintenance, expenses, dashboard, analytics


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await get_pool()
    await init_db()
    yield
    # Shutdown
    await close_pool()


app = FastAPI(
    title="FleetFlow API",
    description="Fleet & Logistics Management System API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(vehicles.router, prefix="/api")
app.include_router(drivers.router, prefix="/api")
app.include_router(trips.router, prefix="/api")
app.include_router(maintenance.router, prefix="/api")
app.include_router(expenses.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/")
async def root():
    return {
        "message": "Welcome to FleetFlow API",
        "docs": "/docs",
        "health": "/health"
    }
