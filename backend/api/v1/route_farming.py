from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import farming as farming_repo
from schemas.farming import (
    FarmMissionCreate,
    FarmMissionResponse,
    ActiveFarmingResponse,
    StartFarmingRequest
)
from typing import List

router = APIRouter()


@router.get("/missions", response_model=List[FarmMissionResponse])
async def get_active_missions(
    db: AsyncSession = Depends(get_db)
):
    """Get all active farming missions"""
    missions = await farming_repo.get_active_missions(db)
    return missions


@router.get("/missions/{mission_id}", response_model=FarmMissionResponse)
async def get_mission(
    mission_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get farming mission by ID"""
    mission = await farming_repo.get_mission_by_id(db, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    return mission


@router.post("/missions", response_model=FarmMissionResponse)
async def create_mission(
    mission_data: FarmMissionCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new farming mission (admin only)"""
    mission = await farming_repo.create_mission(
        db=db,
        name=mission_data.name,
        description=mission_data.description,
        duration_minutes=mission_data.duration_minutes,
        base_coins=mission_data.base_coins,
        base_experience=mission_data.base_experience,
        **mission_data.model_dump(exclude={"name", "description", "duration_minutes", "base_coins", "base_experience"}, exclude_unset=True)
    )
    return mission


@router.get("/user/{user_id}/active", response_model=List[ActiveFarmingResponse])
async def get_user_active_farming(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get user's active farming sessions"""
    farming_sessions = await farming_repo.get_user_active_farming(db, user_id)
    return farming_sessions


@router.get("/user/{user_id}/completed", response_model=List[ActiveFarmingResponse])
async def get_user_completed_farming(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get user's completed farming sessions"""
    farming_sessions = await farming_repo.get_completed_farming(db, user_id)
    return farming_sessions


@router.post("/start", response_model=ActiveFarmingResponse)
async def start_farming(
    farming_data: StartFarmingRequest,
    db: AsyncSession = Depends(get_db)
):
    """Start a farming session"""
    farming = await farming_repo.start_farming(
        db=db,
        user_id=farming_data.user_id,
        pet_id=farming_data.pet_id,
        mission_id=farming_data.mission_id,
        estimated_coins=farming_data.estimated_coins,
        estimated_experience=farming_data.estimated_experience
    )
    if not farming:
        raise HTTPException(status_code=404, detail="Mission not found")
    return farming


@router.get("/{farming_id}/check")
async def check_farming_complete(
    farming_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Check if farming session is complete"""
    is_complete = await farming_repo.check_farming_complete(db, farming_id)
    return {"farming_id": farming_id, "is_complete": is_complete}


@router.post("/{farming_id}/claim")
async def claim_farming_reward(
    farming_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Claim farming rewards"""
    rewards = await farming_repo.claim_farming_reward(db, farming_id)
    if not rewards:
        raise HTTPException(
            status_code=400,
            detail="Farming not complete or already claimed"
        )
    return rewards


@router.delete("/{farming_id}/cancel")
async def cancel_farming(
    farming_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Cancel farming session"""
    success = await farming_repo.cancel_farming(db, farming_id)
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Farming not found or already claimed"
        )
    return {"message": "Farming cancelled successfully"}
