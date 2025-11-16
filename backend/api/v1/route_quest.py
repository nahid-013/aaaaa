from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import quest as quest_repo
from schemas.quest import QuestCreate, QuestResponse, UserQuestResponse
from typing import List, Optional

router = APIRouter()


@router.get("/", response_model=List[QuestResponse])
async def get_active_quests(
    db: AsyncSession = Depends(get_db)
):
    """Get all active quests"""
    quests = await quest_repo.get_active_quests(db)
    return quests


@router.get("/{quest_id}", response_model=QuestResponse)
async def get_quest(
    quest_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get quest by ID"""
    quest = await quest_repo.get_quest_by_id(db, quest_id)
    if not quest:
        raise HTTPException(status_code=404, detail="Quest not found")
    return quest


@router.get("/type/{quest_type}", response_model=List[QuestResponse])
async def get_quests_by_type(
    quest_type: str,
    db: AsyncSession = Depends(get_db)
):
    """Get quests by type"""
    quests = await quest_repo.get_quests_by_type(db, quest_type)
    return quests


@router.get("/available/{user_level}", response_model=List[QuestResponse])
async def get_available_quests(
    user_level: int,
    db: AsyncSession = Depends(get_db)
):
    """Get quests available for user level"""
    quests = await quest_repo.get_available_quests(db, user_level)
    return quests


@router.get("/user/{user_id}/quests", response_model=List[UserQuestResponse])
async def get_user_quests(
    user_id: int,
    completed: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get user's quests"""
    quests = await quest_repo.get_user_quests(db, user_id, completed=completed)
    return quests


@router.post("/", response_model=QuestResponse)
async def create_quest(
    quest_data: QuestCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new quest (admin only)"""
    quest = await quest_repo.create_quest(
        db=db,
        name=quest_data.name,
        quest_type=quest_data.quest_type,
        description=quest_data.description,
        goal_amount=quest_data.goal_amount,
        **quest_data.model_dump(exclude={"name", "quest_type", "description", "goal_amount"}, exclude_unset=True)
    )
    return quest


@router.post("/user/{user_id}/start/{quest_id}", response_model=UserQuestResponse)
async def start_quest(
    user_id: int,
    quest_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Start a quest for user"""
    user_quest = await quest_repo.start_quest(db, user_id, quest_id)
    if not user_quest:
        raise HTTPException(status_code=400, detail="Failed to start quest")
    return user_quest


@router.put("/user-quest/{user_quest_id}/progress", response_model=UserQuestResponse)
async def update_quest_progress(
    user_quest_id: int,
    progress: int,
    db: AsyncSession = Depends(get_db)
):
    """Update quest progress"""
    user_quest = await quest_repo.update_progress(db, user_quest_id, progress)
    if not user_quest:
        raise HTTPException(status_code=404, detail="User quest not found")
    return user_quest


@router.post("/user-quest/{user_quest_id}/complete")
async def complete_quest(
    user_quest_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Mark quest as completed"""
    success = await quest_repo.complete_quest(db, user_quest_id)
    if not success:
        raise HTTPException(status_code=404, detail="User quest not found")
    return {"message": "Quest completed"}


@router.post("/user-quest/{user_quest_id}/claim", response_model=UserQuestResponse)
async def claim_quest_reward(
    user_quest_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Claim quest reward"""
    user_quest = await quest_repo.claim_reward(db, user_quest_id)
    if not user_quest:
        raise HTTPException(
            status_code=400,
            detail="Quest not completed or reward already claimed"
        )
    return user_quest
