from datetime import timedelta
from typing import Optional
from uuid import UUID
from src.core.security import create_access_token, decode_access_token
from src.core.config import settings


def create_token(user_id: UUID, email: str, role: str) -> str:
    """Create access token for user."""
    token_data = {
        "sub": str(user_id),
        "email": email,
        "role": role
    }
    return create_access_token(token_data)


def verify_token(token: str) -> Optional[dict]:
    """Verify and decode access token."""
    return decode_access_token(token)


def get_token_expiry() -> timedelta:
    """Get token expiry time."""
    return timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
