from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from typing import Annotated
from uuid import UUID

from src.core.database import get_db
from src.core.dependencies import get_current_user
from src.core.exceptions import AuthenticationError, NotFoundError
from src.auth.schemas import UserCreate, UserResponse, LoginRequest, TokenResponse, UserUpdate
from src.auth.crud import create_user, authenticate_user, get_user_by_id, list_users, update_user, delete_user
from src.auth.service import create_token
from src.auth.models import User, Role


router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Register a new user."""
    try:
        user_dict = user_data.model_dump()
        user = await create_user(session, user_dict)
        return UserResponse.model_validate(user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Login user and return access token."""
    user = await authenticate_user(session, login_data.email, login_data.password)
    if not user:
        raise AuthenticationError("Invalid email or password")
    
    token = create_token(user.id, user.email, user.role)
    
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Get current user information."""
    return UserResponse.model_validate(current_user)


@router.get("/users", response_model=list[UserResponse])
async def get_users(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    skip: int = 0,
    limit: int = 100
):
    """List all users (supervisor only)."""
    if current_user.role != Role.SUPERVISOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Supervisor access required"
        )
    
    users = await list_users(session, skip=skip, limit=limit)
    return [UserResponse.model_validate(user) for user in users]


@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user_endpoint(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    user_data: UserUpdate
):
    """Update user (supervisor only)."""
    if current_user.role != Role.SUPERVISOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Supervisor access required"
        )
    
    update_dict = user_data.model_dump(exclude_unset=True)
    user = await update_user(session, user_id, update_dict)
    
    if not user:
        raise NotFoundError("User not found")
    
    return UserResponse.model_validate(user)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_endpoint(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Delete user (supervisor only)."""
    if current_user.role != Role.SUPERVISOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Supervisor access required"
        )
    
    success = await delete_user(session, user_id)
    if not success:
        raise NotFoundError("User not found")
