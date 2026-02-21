import asyncpg
from typing import Optional
from app.config import settings

pool: Optional[asyncpg.Pool] = None


async def get_pool() -> asyncpg.Pool:
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(
            settings.DATABASE_URL,
            min_size=5,
            max_size=20
        )
    return pool


async def close_pool():
    global pool
    if pool:
        await pool.close()
        pool = None


async def get_connection():
    p = await get_pool()
    async with p.acquire() as connection:
        yield connection


async def init_db():
    """Initialize database with all tables"""
    p = await get_pool()
    async with p.acquire() as conn:
        # Create users table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL DEFAULT 'dispatcher',
                is_active BOOLEAN DEFAULT true,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        # Create vehicles table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                name VARCHAR(255) NOT NULL,
                license_plate VARCHAR(50) UNIQUE NOT NULL,
                vehicle_type VARCHAR(50) NOT NULL,
                max_capacity_kg DECIMAL(10,2) NOT NULL,
                odometer_km DECIMAL(10,2) DEFAULT 0,
                status VARCHAR(50) DEFAULT 'available',
                region VARCHAR(100),
                purchase_date DATE,
                purchase_cost DECIMAL(10,2),
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                CONSTRAINT check_vehicle_status CHECK (status IN ('available', 'on_trip', 'in_shop', 'out_of_service')),
                CONSTRAINT check_capacity_positive CHECK (max_capacity_kg > 0)
            )
        """)
        
        # Create drivers table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS drivers (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                full_name VARCHAR(255) NOT NULL,
                license_number VARCHAR(100) UNIQUE NOT NULL,
                license_category VARCHAR(50) NOT NULL,
                license_expiry_date DATE NOT NULL,
                phone VARCHAR(20),
                email VARCHAR(255),
                status VARCHAR(50) DEFAULT 'off_duty',
                safety_score DECIMAL(5,2) DEFAULT 100.0,
                total_trips INTEGER DEFAULT 0,
                completed_trips INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                CONSTRAINT check_driver_status CHECK (status IN ('on_duty', 'off_duty', 'on_trip', 'suspended'))
            )
        """)
        
        # Create trips table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS trips (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                vehicle_id UUID NOT NULL REFERENCES vehicles(id),
                driver_id UUID NOT NULL REFERENCES drivers(id),
                origin VARCHAR(255) NOT NULL,
                destination VARCHAR(255) NOT NULL,
                cargo_weight_kg DECIMAL(10,2) NOT NULL,
                cargo_description TEXT,
                distance_km DECIMAL(10,2),
                status VARCHAR(50) DEFAULT 'draft',
                scheduled_departure TIMESTAMP,
                actual_departure TIMESTAMP,
                actual_arrival TIMESTAMP,
                start_odometer DECIMAL(10,2),
                end_odometer DECIMAL(10,2),
                created_by UUID REFERENCES users(id),
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                CONSTRAINT check_cargo_positive CHECK (cargo_weight_kg > 0),
                CONSTRAINT check_trip_status CHECK (status IN ('draft', 'dispatched', 'in_progress', 'completed', 'cancelled'))
            )
        """)
        
        # Create maintenance_logs table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_logs (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                vehicle_id UUID NOT NULL REFERENCES vehicles(id),
                service_type VARCHAR(100) NOT NULL,
                description TEXT NOT NULL,
                cost DECIMAL(10,2),
                service_date DATE NOT NULL,
                odometer_at_service DECIMAL(10,2),
                performed_by VARCHAR(255),
                next_service_date DATE,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        # Create expenses table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                vehicle_id UUID NOT NULL REFERENCES vehicles(id),
                trip_id UUID REFERENCES trips(id),
                expense_type VARCHAR(50) NOT NULL,
                amount DECIMAL(10,2) NOT NULL,
                fuel_liters DECIMAL(10,2),
                odometer_reading DECIMAL(10,2),
                expense_date DATE NOT NULL,
                notes TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        # Create indexes
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_vehicles_status ON vehicles(status)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_vehicles_type ON vehicles(vehicle_type)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_vehicles_region ON vehicles(region)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_drivers_status ON drivers(status)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_drivers_license_expiry ON drivers(license_expiry_date)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_trips_status ON trips(status)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_trips_vehicle ON trips(vehicle_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_trips_driver ON trips(driver_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_maintenance_vehicle ON maintenance_logs(vehicle_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_expenses_vehicle ON expenses(vehicle_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(expense_date)")
