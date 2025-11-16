from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from db.models.battle import BattleStatus


class BattleCreate(BaseModel):
    pet_ids: List[int]  # Up to 3 pets
    defender_id: Optional[int] = None  # If None, match with random opponent


class BattleParticipantResponse(BaseModel):
    id: int
    pet_id: int
    position: int
    damage_dealt: int
    damage_taken: int
    is_alive: bool

    class Config:
        from_attributes = True


class BattleResponse(BaseModel):
    id: int
    initiator_id: int
    defender_id: Optional[int]
    status: BattleStatus
    winner_id: Optional[int]
    coins_reward: int
    experience_reward: int
    ton_reward: int
    battle_log: Optional[dict]
    participants: List[BattleParticipantResponse]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BattleResult(BaseModel):
    battle_id: int
    winner_id: int
    loser_id: int
    rewards: dict
    battle_summary: str
