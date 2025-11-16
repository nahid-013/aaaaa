from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class SoloRunStart(BaseModel):
    """Start a solo run with a pet"""
    pet_id: int = Field(..., description="ID of the pet to use for the run")


class SoloRunComplete(BaseModel):
    """Complete a solo run with performance metrics"""
    distance: float = Field(..., ge=0, description="Distance covered in the run")
    obstacles_cleared: int = Field(..., ge=0, description="Number of obstacles successfully cleared")
    duration: float = Field(..., ge=0, le=60, description="Duration of the run in seconds")
    perfect_run: bool = Field(default=False, description="Whether the run was completed without hitting obstacles")


class RunReward(BaseModel):
    """Reward from a solo run"""
    coins: int = Field(default=0, ge=0)
    ton: float = Field(default=0.0, ge=0.0)
    experience: int = Field(default=0, ge=0)
    case_id: Optional[int] = None
    case_name: Optional[str] = None


class SoloRunResponse(BaseModel):
    """Response for a solo run session"""
    id: int
    pet_id: int
    user_id: int

    # Run metrics
    distance: float
    obstacles_cleared: int
    duration: float
    perfect_run: bool

    # Rewards
    coins_earned: int
    ton_earned: float
    experience_earned: int
    case_earned: Optional[int] = None

    # Timestamps
    started_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class SoloRunWithRewards(SoloRunResponse):
    """Solo run response with detailed rewards"""
    rewards: RunReward
    pet_name: str
    pet_level: int

    model_config = ConfigDict(from_attributes=True)
