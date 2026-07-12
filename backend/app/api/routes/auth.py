"""
KrishiMitra AI - Auth API Routes
Registration, login, token refresh, logout
"""
from datetime import timedelta
from fastapi import APIRouter, HTTPException, status, Depends
from loguru import logger
from app.core.config import settings
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token,
    get_current_user_id
)
from app.models.schemas import FarmerCreate, LoginRequest, TokenResponse, FarmerResponse
from app.services.firebase_auth_service import register_farmer, authenticate_user, authenticate_google_user, get_user_by_id
from datetime import datetime

router = APIRouter()


def _farmer_to_response(farmer: dict) -> FarmerResponse:
    """Convert MongoDB farmer document to Pydantic response model."""
    farmer["id"] = str(farmer["_id"])
    return FarmerResponse(**{k: v for k, v in farmer.items() if k != "_id"})


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED,
             summary="Register a new farmer account")
async def register(farmer_data: FarmerCreate):
    """Register a farmer using the Firebase-UID-backed local auth store."""
    try:
        registered_farmer = register_farmer({
            **farmer_data.model_dump(exclude_none=True),
            'password': farmer_data.password,
            'firebase_uid': farmer_data.firebase_uid,
            'google_id': farmer_data.google_id,
            'provider': farmer_data.provider,
        })
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    farmer_id = registered_farmer['id']
    access_token = create_access_token(
        subject={"sub": farmer_id, "email": farmer_data.email, "role": "farmer"},
        expires_delta=timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    refresh_token = create_refresh_token(farmer_id)

    logger.success(f"New farmer registered: {farmer_data.email}")

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        farmer=FarmerResponse(**registered_farmer),
    )


@router.post("/login", response_model=TokenResponse, summary="Login and get JWT tokens")
async def login(credentials: LoginRequest):
    """Login with email and password, returns JWT access & refresh tokens."""
    provider = credentials.provider or ('google' if credentials.google_id else 'local')
    if provider == 'google' and credentials.google_id:
        farmer = authenticate_google_user(str(credentials.email), credentials.google_id)
    else:
        firebase_uid = credentials.firebase_uid or credentials.__dict__.get('uid')
        farmer = authenticate_user(str(credentials.email), credentials.password or '', firebase_uid)

    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    farmer_id = farmer["id"]
    access_token = create_access_token(
        subject={"sub": farmer_id, "email": farmer["email"], "role": farmer.get("role", "farmer")},
    )
    refresh_token = create_refresh_token(farmer_id)

    logger.info(f"Farmer logged in: {farmer['email']}")
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        farmer=FarmerResponse(**farmer),
    )


@router.post("/refresh", summary="Refresh access token")
async def refresh_token(data: dict):
    """Exchange a valid refresh token for a new access token."""
    token = data.get("refresh_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="refresh_token required")

    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    farmer_id = payload.get("sub")
    farmer = get_user_by_id(farmer_id)

    if not farmer:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Farmer not found")

    new_access = create_access_token(
        subject={"sub": farmer_id, "email": farmer["email"], "role": farmer.get("role", "farmer")}
    )
    return {"access_token": new_access, "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60}


@router.post("/logout", summary="Logout (client-side token deletion)")
async def logout(user_id: str = Depends(get_current_user_id)):
    """
    Logout endpoint. In production, implement token blacklisting with Redis.
    For now, instruct client to delete stored tokens.
    """
    logger.info(f"Farmer {user_id} logged out")
    return {"message": "Logged out successfully. Please delete tokens from client storage."}


@router.get("/me", response_model=FarmerResponse, summary="Get current farmer profile")
async def get_me(user_id: str = Depends(get_current_user_id)):
    """Return the currently authenticated farmer's profile."""
    farmer = get_user_by_id(user_id)
    if not farmer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer not found")
    return farmer
