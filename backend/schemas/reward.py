from pydantic import BaseModel
from typing import Optional
from datetime import date


class DailyRewardClaim(BaseModel):
    pet_id: Optional[int] = None


class DailyRewardResponse(BaseModel):
    id: int
    user_id: int
    pet_id: Optional[int]
    reward_date: date
    coins_collected: int
    experience_collected: int
    ton_collected: float
    total_claims_today: int
    max_claims_per_day: int
    can_claim_more: bool

    class Config:
        from_attributes = True


class RewardSummary(BaseModel):
    coins: int
    experience: int
    ton: float
    message: str
