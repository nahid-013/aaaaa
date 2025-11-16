from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class QuestBase(BaseModel):
    """Базовая схема квеста"""
    title: str = Field(..., min_length=1, max_length=200)
    description: str
    quest_type: str = Field(..., pattern="^(daily|weekly|story|achievement)$")
    difficulty: str = Field(..., pattern="^(easy|medium|hard|expert)$")


class QuestCreate(QuestBase):
    """Схема создания квеста"""
    required_level: int = Field(default=1, ge=1)
    required_element_id: Optional[int] = None
    required_pet_rarity: Optional[str] = Field(None, pattern="^(common|rare|epic|legendary|mythic)$")
    energy_cost: int = Field(default=10, ge=0)
    goal_type: str  # win_battles, farm_coins, breed_pets и т.д.
    goal_amount: int = Field(default=1, ge=1)
    reward_coins: int = Field(default=0, ge=0)
    reward_premium: int = Field(default=0, ge=0)
    reward_experience: int = Field(default=0, ge=0)
    reward_item_id: Optional[int] = None
    reward_item_amount: int = Field(default=0, ge=0)
    icon_url: Optional[str] = None
    is_repeatable: bool = False
    is_active: bool = True
    available_from: Optional[datetime] = None
    available_until: Optional[datetime] = None


class QuestUpdate(BaseModel):
    """Схема обновления квеста"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    reward_coins: Optional[int] = Field(None, ge=0)
    reward_premium: Optional[int] = Field(None, ge=0)


class QuestResponse(BaseModel):
    """Схема ответа квеста"""
    id: int
    title: str
    description: str
    quest_type: str
    difficulty: str
    required_level: int
    required_element_id: Optional[int] = None
    required_pet_rarity: Optional[str] = None
    energy_cost: int
    goal_type: str
    goal_amount: int
    reward_coins: int
    reward_premium: int
    reward_experience: int
    reward_item_id: Optional[int] = None
    reward_item_amount: int
    icon_url: Optional[str] = None
    is_repeatable: bool
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class UserQuestResponse(BaseModel):
    """Схема прогресса квеста пользователя"""
    id: int
    user_id: int
    quest_id: int
    progress: int
    is_completed: bool
    is_claimed: bool
    started_at: datetime
    completed_at: Optional[datetime] = None
    claimed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class UserQuestWithQuest(UserQuestResponse):
    """Прогресс квеста с информацией о квесте"""
    quest: QuestResponse

    model_config = ConfigDict(from_attributes=True)


class StartQuestRequest(BaseModel):
    """Запрос начала квеста"""
    quest_id: int
    pet_id: int


class ClaimQuestRewardRequest(BaseModel):
    """Запрос получения награды"""
    user_quest_id: int


class QuestProgress(BaseModel):
    """Прогресс квеста"""
    quest_id: int
    current_progress: int
    goal_amount: int
    progress_percentage: float
    is_completed: bool
