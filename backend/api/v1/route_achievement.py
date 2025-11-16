from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import achievement as achievement_repo
from schemas.achievement import (
    AchievementCreate,
    AchievementResponse,
    UserAchievementResponse
)
from typing import List

router = APIRouter()


@router.get("/", response_model=List[AchievementResponse])
async def get_all_achievements(
    db: AsyncSession = Depends(get_db)
):
    """Get all achievements"""
    achievements = await achievement_repo.get_all_achievements(db)
    return achievements


@router.get("/{achievement_id}", response_model=AchievementResponse)
async def get_achievement(
    achievement_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get achievement by ID"""
    achievement = await achievement_repo.get_achievement_by_id(db, achievement_id)
    if not achievement:
        raise HTTPException(status_code=404, detail="Achievement not found")
    return achievement


@router.get("/type/{achievement_type}", response_model=List[AchievementResponse])
async def get_achievements_by_type(
    achievement_type: str,
    db: AsyncSession = Depends(get_db)
):
    """Get achievements by type"""
    achievements = await achievement_repo.get_achievements_by_type(db, achievement_type)
    return achievements


@router.get("/user/{user_id}/achievements", response_model=List[UserAchievementResponse])
async def get_user_achievements(
    user_id: int,
    unlocked_only: bool = False,
    db: AsyncSession = Depends(get_db)
):
    """Get user's achievements"""
    achievements = await achievement_repo.get_user_achievements(db, user_id, unlocked_only)
    return achievements


@router.get("/user/{user_id}/unclaimed", response_model=List[UserAchievementResponse])
async def get_unclaimed_achievements(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get user's unclaimed achievements"""
    achievements = await achievement_repo.get_unclaimed_achievements(db, user_id)
    return achievements


@router.post("/", response_model=AchievementResponse)
async def create_achievement(
    achievement_data: AchievementCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new achievement (admin only)"""
    achievement = await achievement_repo.create_achievement(
        db=db,
        name=achievement_data.name,
        achievement_type=achievement_data.achievement_type,
        description=achievement_data.description,
        goal_amount=achievement_data.goal_amount,
        **achievement_data.model_dump(exclude={"name", "achievement_type", "description", "goal_amount"}, exclude_unset=True)
    )
    return achievement


@router.post("/user/{user_id}/init/{achievement_id}", response_model=UserAchievementResponse)
async def init_user_achievement(
    user_id: int,
    achievement_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Initialize achievement for user"""
    user_achievement = await achievement_repo.init_user_achievement(
        db=db,
        user_id=user_id,
        achievement_id=achievement_id
    )
    return user_achievement


@router.put("/user/{user_id}/update/{achievement_id}", response_model=UserAchievementResponse)
async def update_achievement_progress(
    user_id: int,
    achievement_id: int,
    amount: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Update achievement progress"""
    user_achievement = await achievement_repo.update_progress(
        db=db,
        user_id=user_id,
        achievement_id=achievement_id,
        amount=amount
    )
    if not user_achievement:
        raise HTTPException(status_code=404, detail="Achievement not found")
    return user_achievement


@router.post("/user/{user_id}/unlock/{achievement_id}", response_model=UserAchievementResponse)
async def unlock_achievement(
    user_id: int,
    achievement_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Unlock achievement for user"""
    user_achievement = await achievement_repo.unlock_achievement(
        db=db,
        user_id=user_id,
        achievement_id=achievement_id
    )
    if not user_achievement:
        raise HTTPException(status_code=404, detail="User achievement not found")
    return user_achievement


@router.post("/user/{user_id}/claim/{achievement_id}")
async def claim_achievement_reward(
    user_id: int,
    achievement_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Claim achievement reward"""
    rewards = await achievement_repo.claim_achievement(
        db=db,
        user_id=user_id,
        achievement_id=achievement_id
    )
    if not rewards:
        raise HTTPException(
            status_code=400,
            detail="Achievement not unlocked or already claimed"
        )
    return rewards
