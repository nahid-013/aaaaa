from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import date


class ElementBase(BaseModel):
    """Базовая схема стихии"""
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    icon_url: Optional[str] = None
    strong_against_id: Optional[int] = None
    weak_against_id: Optional[int] = None


class ElementCreate(ElementBase):
    """Схема создания стихии"""
    pass


class ElementUpdate(BaseModel):
    """Схема обновления стихии"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None
    icon_url: Optional[str] = None
    strong_against_id: Optional[int] = None
    weak_against_id: Optional[int] = None
    is_season_boosted: Optional[bool] = None
    season_boost_multiplier: Optional[float] = Field(None, ge=1.0, le=3.0)
    season_start: Optional[date] = None
    season_end: Optional[date] = None


class ElementResponse(ElementBase):
    """Схема ответа стихии"""
    id: int
    is_season_boosted: bool
    season_boost_multiplier: float
    season_start: Optional[date] = None
    season_end: Optional[date] = None
    current_multiplier: float

    model_config = ConfigDict(from_attributes=True)


class ElementWithRelations(ElementResponse):
    """Стихия с отношениями"""
    strong_against: Optional[ElementResponse] = None
    weak_against: Optional[ElementResponse] = None

    model_config = ConfigDict(from_attributes=True)
