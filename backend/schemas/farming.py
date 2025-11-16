from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timedelta


class FarmMissionBase(BaseModel):
    """Базовая схема фарм-миссии"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class FarmMissionCreate(FarmMissionBase):
    """Создание фарм-миссии"""
    required_level: int = Field(default=1, ge=1)
    required_stamina: int = Field(default=10, ge=1)
    energy_cost: int = Field(default=20, ge=1)
    duration_minutes: int = Field(default=60, ge=1)
    base_coins_min: int = Field(..., ge=0)
    base_coins_max: int = Field(..., ge=0)
    experience_reward: int = Field(default=0, ge=0)
    element_bonus_multiplier: float = Field(default=1.0, ge=1.0, le=3.0)
    icon_url: Optional[str] = None


class FarmMissionResponse(BaseModel):
    """Ответ фарм-миссии"""
    id: int
    name: str
    description: Optional[str] = None
    required_level: int
    required_stamina: int
    energy_cost: int
    duration_minutes: int
    base_coins_min: int
    base_coins_max: int
    experience_reward: int
    element_bonus_multiplier: float
    icon_url: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class StartFarmingRequest(BaseModel):
    """Запрос начала фарма"""
    mission_id: int
    pet_id: int


class ActiveFarmingResponse(BaseModel):
    """Активная фарм-сессия"""
    id: int
    user_id: int
    pet_id: int
    mission_id: int
    started_at: datetime
    ends_at: datetime
    is_completed: bool
    is_claimed: bool
    estimated_coins: int
    estimated_experience: int
    is_ready: bool
    time_remaining: timedelta
    progress_percentage: float

    model_config = ConfigDict(from_attributes=True)


class ClaimFarmingRewardRequest(BaseModel):
    """Забрать награду с фарма"""
    farming_id: int


class FarmingRewardResponse(BaseModel):
    """Награда с фарма"""
    coins: int
    experience: int
