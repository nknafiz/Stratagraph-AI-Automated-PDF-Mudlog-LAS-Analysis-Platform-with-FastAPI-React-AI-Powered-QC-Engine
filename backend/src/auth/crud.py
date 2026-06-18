from sqlmodel import Session, select
from typing import Optional
from uuid import UUID
from src.auth.models import User, Role
from src.core.security import get_password_hash, verify_password


async def create_user(session: Session, user_data: dict) -> User:
    """Create a new user."""
    # Check if email already exists
    existing_user = await get_user_by_email(session, user_data["email"])
    if existing_user:
        raise ValueError("Email already registered")
    
    # Hash password
    hashed_password = get_password_hash(user_data.pop("password"))
    
    db_user = User(
        **user_data,
        hashed_password=hashed_password
    )
    
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user


async def get_user_by_email(session: Session, email: str) -> Optional[User]:
    """Get user by email."""
    statement = select(User).where(User.email == email)
    result = await session.exec(statement)
    return result.first()


async def get_user_by_id(session: Session, user_id: UUID) -> Optional[User]:
    """Get user by ID."""
    statement = select(User).where(User.id == user_id)
    result = await session.exec(statement)
    return result.first()


async def authenticate_user(session: Session, email: str, password: str) -> Optional[User]:
    """Authenticate user with email and password."""
    user = await get_user_by_email(session, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user


async def list_users(session: Session, skip: int = 0, limit: int = 100) -> list[User]:
    """List all users."""
    statement = select(User).offset(skip).limit(limit)
    result = await session.exec(statement)
    return result.all()


async def update_user(session: Session, user_id: UUID, user_data: dict) -> Optional[User]:
    """Update user."""
    user = await get_user_by_id(session, user_id)
    if not user:
        return None
    
    for key, value in user_data.items():
        if hasattr(user, key) and value is not None:
            setattr(user, key, value)
    
    await session.commit()
    await session.refresh(user)
    return user


async def delete_user(session: Session, user_id: UUID) -> bool:
    """Delete user."""
    user = await get_user_by_id(session, user_id)
    if not user:
        return False
    
    await session.delete(user)
    await session.commit()
    return True
