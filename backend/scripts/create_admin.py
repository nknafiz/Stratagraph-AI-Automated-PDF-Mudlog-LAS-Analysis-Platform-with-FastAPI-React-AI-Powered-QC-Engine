#!/usr/bin/env python3
"""
Script to create initial admin/superuser account for the Stratagraph QC Platform.
Run this script after setting up the database to create the first admin user.
"""

import asyncio
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import select
from src.core.database import async_engine, get_async_session
from src.core.security import get_password_hash

# Import all models to ensure relationships are resolved
from src.auth.models import User, Role
from src.upload.models import UploadedFile
from src.reports.models import QCReportRecord, QCCheck
from src.overrides.models import Override, OverrideAudit


async def create_admin_user(email: str, password: str):
    """Create an admin user with the given email and password."""
    from sqlmodel.ext.asyncio.session import AsyncSession
    
    async with AsyncSession(async_engine) as session:
        # Check if user already exists
        statement = select(User).where(User.email == email)
        result = await session.exec(statement)
        existing_user = result.first()
        
        if existing_user:
            print(f"User with email {email} already exists.")
            return False
        
        # Create admin user
        hashed_password = get_password_hash(password)
        admin_user = User(
            email=email,
            hashed_password=hashed_password,
            role=Role.SUPERVISOR,
            is_active=True
        )
        
        session.add(admin_user)
        await session.commit()
        await session.refresh(admin_user)
        
        print(f"Admin user created successfully!")
        print(f"Email: {email}")
        print(f"Role: {admin_user.role.value}")
        print(f"User ID: {admin_user.id}")
        return True


async def main():
    """Main function to create admin user."""
    print("=== Stratagraph QC Platform - Admin User Creation ===")
    print()
    
    # Get email and password from environment variables or prompt
    email = os.getenv("ADMIN_EMAIL", "admin@stratagraph.com")
    password = os.getenv("ADMIN_PASSWORD", "admin123")
    
    print(f"Creating admin user with email: {email}")
    print(f"Password: {password}")
    print()
    
    confirm = input("Do you want to proceed? (y/n): ")
    if confirm.lower() != 'y':
        print("Aborted.")
        return
    
    try:
        success = await create_admin_user(email, password)
        if success:
            print()
            print("You can now log in to the application with:")
            print(f"  Email: {email}")
            print(f"  Password: {password}")
            print()
            print("IMPORTANT: Change the default password after first login!")
        else:
            print()
            print("Admin user creation failed or user already exists.")
    except Exception as e:
        print(f"Error creating admin user: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await async_engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
