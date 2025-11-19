from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import pet as pet_repo
from db.repository import user as user_repo
from schemas.pet import PetCreate, PetUpdate, PetResponse, PetCareAction
from api.v1.dependencies import get_admin_user
from typing import List

router = APIRouter()


@router.post("/", response_model=PetResponse)
async def create_pet(
    pet: PetCreate,
    owner_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Create a new pet (Admin only)"""
    # Verify owner exists
    owner = await user_repo.get_user_by_id(db, owner_id)
    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")

    new_pet = await pet_repo.create_pet(db, owner_id, pet)
    return new_pet


@router.get("/{pet_id}", response_model=PetResponse)
async def get_pet(
    pet_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get pet by ID"""
    pet = await pet_repo.get_pet_by_id(db, pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet not found")
    return pet


@router.get("/user/{user_id}", response_model=List[PetResponse])
async def get_user_pets(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get all pets owned by a user"""
    pets = await pet_repo.get_user_pets(db, user_id)
    return pets


@router.put("/{pet_id}", response_model=PetResponse)
async def update_pet(
    pet_id: int,
    pet_update: PetUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update pet information"""
    pet = await pet_repo.get_pet_by_id(db, pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet not found")

    if pet_update.name:
        pet.name = pet_update.name

    if pet_update.is_active is not None:
        pet.is_active = pet_update.is_active

    await db.flush()
    await db.refresh(pet)
    return pet


@router.post("/{pet_id}/care", response_model=PetResponse)
async def care_for_pet(
    pet_id: int,
    action: PetCareAction,
    db: AsyncSession = Depends(get_db)
):
    """Care for a pet (feed, play, heal)"""
    if action.action == "feed":
        pet = await pet_repo.feed_pet(db, pet_id)
        if not pet:
            raise HTTPException(
                status_code=400,
                detail="Cannot feed pet. Either pet not found or cooldown active (2 hours)"
            )
    elif action.action == "play":
        pet = await pet_repo.play_with_pet(db, pet_id)
        if not pet:
            raise HTTPException(
                status_code=400,
                detail="Cannot play with pet. Either pet not found or cooldown active (1 hour)"
            )
    elif action.action == "heal":
        pet = await pet_repo.heal_pet(db, pet_id)
        if not pet:
            raise HTTPException(status_code=404, detail="Pet not found")
    else:
        raise HTTPException(status_code=400, detail="Invalid action")

    return pet


@router.post("/{pet_id}/assign/{new_owner_id}", response_model=PetResponse)
async def assign_pet_to_owner(
    pet_id: int,
    new_owner_id: int,
    db: AsyncSession = Depends(get_db),
    admin_user = Depends(get_admin_user)
):
    """
    Assign an existing pet to a new owner (Admin only).

    Cannot assign pets that are in NFT format - they must be unminted first.

    - **pet_id**: ID of the pet to assign
    - **new_owner_id**: ID of the user to assign the pet to
    """
    try:
        pet = await pet_repo.assign_pet_to_owner(db, pet_id, new_owner_id)
        await db.commit()
        return pet
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
