from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from db.models.breeding import BreedingStatus


class BreedingCreate(BaseModel):
    parent1_id: int
    parent2_id: int


class BreedingResponse(BaseModel):
    id: int
    owner_id: int
    parent1_id: int
    parent2_id: int
    offspring_id: Optional[int]
    status: BreedingStatus
    coins_cost: int
    started_at: datetime
    completed_at: Optional[datetime]
    is_ready: bool
    created_at: datetime

    class Config:
        from_attributes = True


class BreedingResult(BaseModel):
    breeding_id: int
    offspring_id: int
    message: str
