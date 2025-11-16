from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from decimal import Decimal


class TournamentBase(BaseModel):
    """Базовая схема турнира"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class TournamentCreate(TournamentBase):
    """Создание турнира"""
    entry_fee_coins: int = Field(default=0, ge=0)
    entry_fee_premium: int = Field(default=0, ge=0)
    entry_fee_ton: Decimal = Field(default=Decimal("0"), ge=0, decimal_places=4)
    min_level: int = Field(default=1, ge=1)
    max_participants: int = Field(default=32, ge=2, le=256)
    nft_only: bool = False
    prize_pool_coins: int = Field(default=0, ge=0)
    prize_pool_ton: Decimal = Field(default=Decimal("0"), ge=0, decimal_places=4)
    prize_distribution: dict  # {"1": "50%", "2": "30%", "3": "20%"}
    registration_start: datetime
    registration_end: datetime
    tournament_start: datetime
    tournament_end: datetime


class TournamentUpdate(BaseModel):
    """Обновление турнира"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(upcoming|registration|active|completed)$")


class TournamentResponse(BaseModel):
    """Ответ турнира"""
    id: int
    name: str
    description: Optional[str] = None
    entry_fee_coins: int
    entry_fee_premium: int
    entry_fee_ton: Decimal
    min_level: int
    max_participants: int
    nft_only: bool
    prize_pool_coins: int
    prize_pool_ton: Decimal
    prize_distribution: dict
    status: str
    registration_start: datetime
    registration_end: datetime
    tournament_start: datetime
    tournament_end: datetime
    participant_count: int
    is_registration_open: bool
    is_active: bool
    is_completed: bool
    is_full: bool

    model_config = ConfigDict(from_attributes=True)


class JoinTournamentRequest(BaseModel):
    """Запрос участия в турнире"""
    user_id: int
    pet_id: int


class UpdateParticipantResultRequest(BaseModel):
    """Обновление результатов участника турнира"""
    placement: Optional[int] = None
    total_wins: int = 0
    total_losses: int = 0


class TournamentParticipantResponse(BaseModel):
    """Участник турнира"""
    id: int
    tournament_id: int
    user_id: int
    pet_id: int
    placement: Optional[int] = None
    total_wins: int
    total_losses: int
    prize_won_coins: int
    prize_won_ton: Decimal
    win_rate: float
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TournamentStandings(BaseModel):
    """Турнирная таблица"""
    tournament_id: int
    participants: list[TournamentParticipantResponse]
    total_participants: int
