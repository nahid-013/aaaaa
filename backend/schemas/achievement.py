from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class AchievementBase(BaseModel):
    """Базовая схема достижения"""
    name: str = Field(..., min_length=1, max_length=200)
    description: str


class AchievementCreate(AchievementBase):
    """Создание достижения"""
    achievement_type: str  # total_battles, breed_count, collect_species
    goal_amount: int = Field(..., ge=1)
    reward_coins: int = Field(default=0, ge=0)
    reward_premium: int = Field(default=0, ge=0)
    points: int = Field(default=10, ge=1)
    icon_url: Optional[str] = None
    rarity: str = Field(default="common", pattern="^(common|rare|epic|legendary)$")


class AchievementResponse(BaseModel):
    """Ответ достижения"""
    id: int
    name: str
    description: str
    achievement_type: str
    goal_amount: int
    reward_coins: int
    reward_premium: int
    points: int
    icon_url: Optional[str] = None
    rarity: str
    reward_summary: str

    model_config = ConfigDict(from_attributes=True)


class UserAchievementResponse(BaseModel):
    """Достижение пользователя"""
    id: int
    user_id: int
    achievement_id: int
    progress: int
    is_unlocked: bool
    is_claimed: bool
    unlocked_at: Optional[datetime] = None
    claimed_at: Optional[datetime] = None
    progress_percentage: float
    is_complete: bool

    model_config = ConfigDict(from_attributes=True)


class UserAchievementWithAchievement(UserAchievementResponse):
    """Достижение пользователя с информацией"""
    achievement: AchievementResponse

    model_config = ConfigDict(from_attributes=True)


class ClaimAchievementRequest(BaseModel):
    """Забрать награду за достижение"""
    achievement_id: int


class AchievementRewardResponse(BaseModel):
    """Награда за достижение"""
    coins: int
    premium: int
    points: int
