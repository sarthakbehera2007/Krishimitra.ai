"""
KrishiMitra AI - Security & JWT Authentication
Production-grade authentication with JWT tokens
"""
from datetime import datetime, timedelta, timezone
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.config import settings

# ── Password hashing ─────────────────────────────────────────────────
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
security_scheme = HTTPBearer()


def _normalize_password(password: str) -> str:
    """Trim and cap password length to keep bcrypt compatible with the installed backend."""
    return password.strip()[:72]


def hash_password(password: str) -> str:
    """Hash a plain-text password using bcrypt."""
    return pwd_context.hash(_normalize_password(password))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against its bcrypt hash."""
    return pwd_context.verify(_normalize_password(plain_password), hashed_password)


# ── JWT Tokens ────────────────────────────────────────────────────────
def create_access_token(
    subject: Union[str, dict],
    expires_delta: Optional[timedelta] = None
) -> str:
    """Create a signed JWT access token."""
    if isinstance(subject, dict):
        to_encode = subject.copy()
    else:
        to_encode = {"sub": str(subject)}

    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "access"
    })
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str) -> str:
    """Create a signed JWT refresh token with longer expiry."""
    expire = datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "refresh"
    }
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """Decode and validate a JWT token. Raises HTTPException on failure."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid or expired token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


# ── FastAPI Dependencies ──────────────────────────────────────────────
async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Security(security_scheme)
) -> str:
    """Extract user_id from Bearer token. Use as FastAPI dependency."""
    payload = decode_token(credentials.credentials)
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject"
        )
    return user_id


async def get_current_user_role(
    credentials: HTTPAuthorizationCredentials = Security(security_scheme)
) -> dict:
    """Return full token payload including user_id and role."""
    payload = decode_token(credentials.credentials)
    return {
        "user_id": payload.get("sub"),
        "role": payload.get("role", "farmer"),
        "email": payload.get("email", "")
    }


def require_role(required_role: str):
    """Role-based access control dependency factory."""
    async def role_checker(
        current_user: dict = Depends(get_current_user_role)
    ) -> dict:
        role_hierarchy = {"farmer": 1, "expert": 2, "admin": 3}
        user_level = role_hierarchy.get(current_user["role"], 0)
        required_level = role_hierarchy.get(required_role, 99)
        if user_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires '{required_role}' role or higher"
            )
        return current_user
    return role_checker
