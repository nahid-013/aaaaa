from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.session import get_db
from db.repository import user as user_repo
from db.repository import pet as pet_repo
from db.models.user import User
from db.models.pet import Pet
from schemas.user import UserResponse
from schemas.pet import PetResponse, PetCreate
from api.v1.dependencies import get_admin_user
from typing import List

router = APIRouter()


@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    admin_user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    admin_user = Depends(get_admin_user)
):
    """Get all users (Admin only)"""
    result = await db.execute(
        select(User).offset(skip).limit(limit)
    )
    users = result.scalars().all()
    return users


@router.put("/users/{user_id}/admin", response_model=UserResponse)
async def toggle_user_admin_status(
    user_id: int,
    admin_user_id: int,
    make_admin: bool,
    db: AsyncSession = Depends(get_db),
    admin_user = Depends(get_admin_user)
):
    """Toggle admin status for a user (Admin only)"""
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_admin = make_admin
    await db.flush()
    await db.refresh(user)
    await db.commit()

    return user


@router.post("/users/{user_id}/pets", response_model=PetResponse)
async def add_pet_to_user(
    user_id: int,
    admin_user_id: int,
    pet: PetCreate,
    db: AsyncSession = Depends(get_db),
    admin_user = Depends(get_admin_user)
):
    """Add a pet to a user (Admin only)"""
    # Verify user exists
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_pet = await pet_repo.create_pet(db, user_id, pet)
    await db.commit()

    return new_pet


@router.delete("/pets/{pet_id}")
async def remove_pet(
    pet_id: int,
    admin_user_id: int,
    db: AsyncSession = Depends(get_db),
    admin_user = Depends(get_admin_user)
):
    """Remove a pet from a user (Admin only)"""
    pet = await pet_repo.get_pet_by_id(db, pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet not found")

    await db.delete(pet)
    await db.commit()

    return {"success": True, "message": f"Pet {pet.name} (ID: {pet_id}) removed successfully"}


@router.get("/users/{user_id}/pets", response_model=List[PetResponse])
async def get_user_pets_admin(
    user_id: int,
    admin_user_id: int,
    db: AsyncSession = Depends(get_db),
    admin_user = Depends(get_admin_user)
):
    """Get all pets for a specific user (Admin only)"""
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    pets = await pet_repo.get_user_pets(db, user_id)
    return pets
