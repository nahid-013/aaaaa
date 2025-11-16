from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class PetSpeciesBase(BaseModel):
    """Базовая схема вида питомца"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    image_url: Optional[str] = None
    icon_url: Optional[str] = None


class PetSpeciesCreate(PetSpeciesBase):
    """Схема создания вида питомца"""
    base_strength: int = Field(default=10, ge=1, le=100)
    base_stamina: int = Field(default=10, ge=1, le=100)
    base_health: int = Field(default=100, ge=10, le=1000)
    base_speed: int = Field(default=10, ge=1, le=100)
    strength_growth: float = Field(default=1.5, ge=0.1, le=10.0)
    stamina_growth: float = Field(default=1.5, ge=0.1, le=10.0)
    health_growth: float = Field(default=5.0, ge=0.1, le=50.0)
    speed_growth: float = Field(default=1.2, ge=0.1, le=10.0)
    rarity: str = Field(default="common", pattern="^(common|rare|epic|legendary|mythic)$")


class PetSpeciesUpdate(BaseModel):
    """Схема обновления вида питомца"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    image_url: Optional[str] = None
    icon_url: Optional[str] = None
    base_strength: Optional[int] = Field(None, ge=1, le=100)
    base_stamina: Optional[int] = Field(None, ge=1, le=100)
    base_health: Optional[int] = Field(None, ge=10, le=1000)
    base_speed: Optional[int] = Field(None, ge=1, le=100)
    rarity: Optional[str] = Field(None, pattern="^(common|rare|epic|legendary|mythic)$")


class PetSpeciesResponse(PetSpeciesBase):
    """Схема ответа вида питомца"""
    id: int
    base_strength: int
    base_stamina: int
    base_health: int
    base_speed: int
    strength_growth: float
    stamina_growth: float
    health_growth: float
    speed_growth: float
    rarity: str
    rarity_multiplier: float

    model_config = ConfigDict(from_attributes=True)


class PetSpeciesStatsAtLevel(BaseModel):
    """Характеристики вида на определенном уровне"""
    level: int
    strength: int
    stamina: int
    health: int
    speed: int
