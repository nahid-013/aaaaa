from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import solo_run as solo_run_repo
from db.repository import pet as pet_repo
from db.repository import user as user_repo
from db.repository import case as case_repo
from schemas.solo_run import (
    SoloRunStart,
    SoloRunComplete,
    SoloRunResponse,
    SoloRunWithRewards,
    RunReward
)
from typing import List

router = APIRouter()


@router.post("/start", response_model=SoloRunResponse)
async def start_solo_run(
    run_data: SoloRunStart,
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Start a new solo run with a selected pet"""
    # Verify pet exists and belongs to user
    pet = await pet_repo.get_pet_by_id(db, run_data.pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet not found")

    if pet.owner_id != user_id:
        raise HTTPException(status_code=403, detail="This pet doesn't belong to you")

    # Check if pet can battle
    if not pet.can_battle:
        raise HTTPException(
            status_code=400,
            detail=f"Pet is not ready for battle. Health: {pet.health}, Mood: {pet.mood}, Satiety: {pet.satiety}, Energy: {pet.energy}"
        )

    # Check energy
    if pet.energy < 20:
        raise HTTPException(status_code=400, detail="Pet doesn't have enough energy")

    # Create run session
    run = await solo_run_repo.create_solo_run(db, run_data.pet_id, user_id)

    # Consume pet energy
    pet.consume_energy(20)

    await db.commit()
    await db.refresh(run)

    return run


@router.post("/{run_id}/complete", response_model=SoloRunWithRewards)
async def complete_solo_run(
    run_id: int,
    completion_data: SoloRunComplete,
    db: AsyncSession = Depends(get_db)
):
    """Complete a solo run and receive rewards"""
    # Get run
    run = await solo_run_repo.get_run_by_id(db, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    if run.completed_at is not None:
        raise HTTPException(status_code=400, detail="Run already completed")

    # Get pet with species
    pet = await pet_repo.get_pet_by_id(db, run.pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet not found")

    # Complete run and calculate rewards
    completed_run = await solo_run_repo.complete_solo_run(
        db, run_id, completion_data, pet
    )

    if not completed_run:
        raise HTTPException(status_code=400, detail="Failed to complete run")

    # Award rewards to user
    user = await user_repo.get_user_by_id(db, run.user_id)
    if user:
        user.coins += completed_run.coins_earned
        user.experience += completed_run.experience_earned
        if completed_run.ton_earned > 0:
            user.ton_balance += completed_run.ton_earned

    # Award experience to pet
    pet.add_experience(completed_run.experience_earned)

    await db.commit()
    await db.refresh(completed_run)
    await db.refresh(pet)

    # Build response with rewards
    case_name = None
    if completed_run.case_earned:
        # Get the user case to get the actual case name
        user_case = await case_repo.get_user_case_by_id(db, completed_run.case_earned)
        if user_case and user_case.case:
            case_name = user_case.case.name

    rewards = RunReward(
        coins=completed_run.coins_earned,
        ton=completed_run.ton_earned,
        experience=completed_run.experience_earned,
        case_id=completed_run.case_earned,
        case_name=case_name
    )

    response = SoloRunWithRewards(
        **completed_run.__dict__,
        rewards=rewards,
        pet_name=pet.name,
        pet_level=pet.level
    )

    return response


@router.get("/history/{user_id}", response_model=List[SoloRunResponse])
async def get_user_run_history(
    user_id: int,
    limit: int = 10,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """Get user's solo run history"""
    runs = await solo_run_repo.get_user_runs(db, user_id, limit, offset)
    return runs


@router.get("/pet/{pet_id}/history", response_model=List[SoloRunResponse])
async def get_pet_run_history(
    pet_id: int,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """Get run history for a specific pet"""
    # Verify pet exists
    pet = await pet_repo.get_pet_by_id(db, pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet not found")

    runs = await solo_run_repo.get_pet_runs(db, pet_id, limit)
    return runs
