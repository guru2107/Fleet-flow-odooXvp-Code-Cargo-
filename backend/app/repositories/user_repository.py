from typing import Optional
from uuid import UUID
import asyncpg


async def create_user(conn: asyncpg.Connection, email: str, password_hash: str, 
                      full_name: str, role: str) -> dict:
    row = await conn.fetchrow(
        """
        INSERT INTO users (email, password_hash, full_name, role)
        VALUES ($1, $2, $3, $4)
        RETURNING id, email, full_name, role, is_active, created_at, updated_at
        """,
        email, password_hash, full_name, role
    )
    return dict(row)


async def get_user_by_email(conn: asyncpg.Connection, email: str) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        SELECT id, email, password_hash, full_name, role, is_active, created_at, updated_at
        FROM users WHERE email = $1
        """,
        email
    )
    return dict(row) if row else None


async def get_user_by_id(conn: asyncpg.Connection, user_id: UUID) -> Optional[dict]:
    row = await conn.fetchrow(
        """
        SELECT id, email, full_name, role, is_active, created_at, updated_at
        FROM users WHERE id = $1
        """,
        user_id
    )
    return dict(row) if row else None
