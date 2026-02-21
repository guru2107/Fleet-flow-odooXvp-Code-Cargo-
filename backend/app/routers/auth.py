from fastapi import APIRouter, Depends, HTTPException, status
import asyncpg
from app.database import get_connection
from app.models.auth import UserCreate, UserLogin, TokenResponse, UserResponse, ForgotPasswordRequest
from app.services import auth_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse)
async def register(user: UserCreate, conn: asyncpg.Connection = Depends(get_connection)):
    try:
        result = await auth_service.register_user(
            conn, user.email, user.password, user.full_name, user.role.value
        )
        return result
    except auth_service.UserExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, conn: asyncpg.Connection = Depends(get_connection)):
    try:
        result = await auth_service.authenticate_user(conn, credentials.email, credentials.password)
        return result
    except auth_service.AuthenticationError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user


@router.post("/forgot-password")
async def forgot_password(request: ForgotPasswordRequest):
    # In production, this would send an email with reset link
    return {"message": "If an account with this email exists, a password reset link has been sent"}
