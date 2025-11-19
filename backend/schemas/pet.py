from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from schemas.pet_species import PetSpeciesResponse


class PetBase(BaseModel):
    """Базовая схема питомца"""
    name: str = Field(..., min_length=1, max_length=50)
    species_id: int
    element_id: int


class PetCreate(PetBase):
    """Схема создания питомца"""
    pass


class PetUpdate(BaseModel):
    """Схема обновления питомца"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    is_active: Optional[bool] = None


class PetCareAction(BaseModel):
    """Действие по уходу за питомцем"""
    action: str = Field(..., pattern="^(feed|play|heal)$")
    value: Optional[float] = Field(None, ge=0, le=100)


class PetFeed(BaseModel):
    """Покормить питомца"""
    item_id: Optional[int] = None  # ID еды из инвентаря
    food_value: float = Field(default=20.0, ge=1.0, le=100.0)


class PetUpgradeRequest(BaseModel):
    """Запрос на апгрейд питомца"""
    stat_type: str = Field(..., pattern="^(strength|stamina|health|speed)$")
    amount: int = Field(default=1, ge=1, le=10)


class PetResponse(BaseModel):
    """Схема ответа питомца"""
    id: int
    name: str
    species_id: int
    element_id: int
    owner_id: int

    # Experience and level
    experience: int
    level: int

    # Care attributes
    health: float
    max_health: int
    mood: float
    satiety: float

    # Combat stats
    strength: int
    stamina: int
    speed: int

    # Energy
    energy: int
    max_energy: int

    # Battle stats
    wins: int
    losses: int
    total_battles: int
    win_rate: float

    # Breeding
    generation: int
    can_breed: bool
    times_bred: int
    parent1_id: Optional[int] = None
    parent2_id: Optional[int] = None

    # NFT
    is_nft: bool
    nft_id: Optional[int] = None

    # Active status
    is_active: bool = False

    # Farm
    total_farm_earnings: int

    # Timestamps
    created_at: datetime
    last_fed: datetime
    last_played: datetime

    # Computed properties
    power_level: int
    can_battle: bool
    is_hungry: bool
    is_tired: bool
    effectiveness_multiplier: float

    # Species info for frontend
    pet_type: Optional[str] = None
    rarity: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class PetWithSpecies(PetResponse):
    """Питомец с информацией о виде"""
    species: PetSpeciesResponse

    model_config = ConfigDict(from_attributes=True)


class PetStats(BaseModel):
    """Статистика питомца"""
    health: float
    max_health: int
    mood: float
    satiety: float
    energy: int
    max_energy: int
    strength: int
    stamina: int
    speed: int
    power_level: int
    can_battle: bool
    effectiveness_multiplier: float


class PetBattleStats(BaseModel):
    """Боевая статистика питомца"""
    total_battles: int
    wins: int
    losses: int
    win_rate: float
    power_level: int


class PetListResponse(BaseModel):
    """Список питомцев"""
    pets: list[PetResponse]
    total: int
    page: int
    page_size: int
