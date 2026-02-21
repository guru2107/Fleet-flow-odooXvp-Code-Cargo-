from typing import Optional
from uuid import UUID
import asyncpg
from app.repositories import user_repository
from app.utils.password import hash_password, verify_password
from app.utils.jwt import create_access_token


class AuthenticationError(Exception):
    pass


class UserExistsError(Exception):
    pass


async def register_user(conn: asyncpg.Connection, email: str, password: str,
                        full_name: str, role: str) -> dict:
    existing = await user_repository.get_user_by_email(conn, email)
    if existing:
        raise UserExistsError("User with this email already exists")
    
    password_hash = hash_password(password)
    user = await user_repository.create_user(conn, email, password_hash, full_name, role)
    return user


async def authenticate_user(conn: asyncpg.Connection, email: str, password: str) -> dict:
    user = await user_repository.get_user_by_email(conn, email)
    if not user:
        raise AuthenticationError("Invalid email or password")
    
    if not verify_password(password, user["password_hash"]):
        raise AuthenticationError("Invalid email or password")
    
    if not user["is_active"]:
        raise AuthenticationError("User account is disabled")
    
    access_token = create_access_token(user["id"], user["email"], user["role"])
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "is_active": user["is_active"],
            "created_at": user["created_at"]
        }
    }


async def get_current_user(conn: asyncpg.Connection, user_id: UUID) -> Optional[dict]:
    return await user_repository.get_user_by_id(conn, user_id)
