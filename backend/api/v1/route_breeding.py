from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import breeding as breeding_repo
from db.repository import user as user_repo
from schemas.breeding import BreedingCreate, BreedingResponse, BreedingResult
from typing import List

router = APIRouter()


@router.post("/", response_model=BreedingResponse)
async def create_breeding(
    breeding: BreedingCreate,
    owner_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Start breeding two identical level 10 pets"""
    # Verify owner exists
    owner = await user_repo.get_user_by_id(db, owner_id)
    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")

    # Create breeding
    new_breeding = await breeding_repo.create_breeding(
        db,
        owner_id,
        breeding.parent1_id,
        breeding.parent2_id
    )

    if not new_breeding:
        raise HTTPException(
            status_code=400,
            detail="Cannot breed these pets. Requirements: both level 10, same species, same element, same generation, owned by you"
        )

    # Deduct coins (cost = 500 * generation)
    from db.repository.pet import get_pet_by_id
    pet = await get_pet_by_id(db, breeding.parent1_id)
    cost = 500 * pet.generation

    if owner.coins < cost:
        await db.rollback()
        raise HTTPException(status_code=400, detail=f"Not enough coins for breeding (costs {cost})")

    await user_repo.add_coins(db, owner_id, -cost)

    await db.commit()
    await db.refresh(new_breeding)

    return new_breeding


@router.post("/{breeding_id}/complete", response_model=BreedingResult)
async def complete_breeding(
    breeding_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Complete breeding, delete parents, and claim offspring"""
    breeding = await breeding_repo.complete_breeding(db, breeding_id)

    if not breeding:
        raise HTTPException(
            status_code=400,
            detail="Cannot complete breeding. Either not found or not ready (takes 24 hours)"
        )

    await db.commit()
    await db.refresh(breeding)

    return BreedingResult(
        breeding_id=breeding.id,
        offspring_id=breeding.offspring_id,
        message=f"Breeding complete! Both parents consumed. Your new Generation pet (ID: {breeding.offspring_id}) is ready!"
    )


@router.get("/{breeding_id}", response_model=BreedingResponse)
async def get_breeding(
    breeding_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get breeding by ID"""
    breeding = await breeding_repo.get_breeding_by_id(db, breeding_id)
    if not breeding:
        raise HTTPException(status_code=404, detail="Breeding not found")
    return breeding


@router.get("/user/{user_id}", response_model=List[BreedingResponse])
async def get_user_breedings(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get all breedings for a user"""
    breedings = await breeding_repo.get_user_breedings(db, user_id)
    return breedings
