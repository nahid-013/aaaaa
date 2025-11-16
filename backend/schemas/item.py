from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ItemBase(BaseModel):
    """Базовая схема предмета"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    item_type: str = Field(..., pattern="^(food|potion|accessory|case|material)$")
    rarity: str = Field(default="common", pattern="^(common|rare|epic|legendary|mythic)$")


class ItemCreate(ItemBase):
    """Схема создания предмета"""
    effect_type: Optional[str] = None
    effect_value: int = Field(default=0, ge=0)
    effect_duration: int = Field(default=0, ge=0)
    buy_price_coins: int = Field(default=0, ge=0)
    buy_price_premium: int = Field(default=0, ge=0)
    sell_price_coins: int = Field(default=0, ge=0)
    icon_url: Optional[str] = None
    is_tradeable: bool = True
    is_consumable: bool = True
    max_stack: int = Field(default=99, ge=1, le=999)


class ItemUpdate(BaseModel):
    """Схема обновления предмета"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    buy_price_coins: Optional[int] = Field(None, ge=0)
    buy_price_premium: Optional[int] = Field(None, ge=0)
    sell_price_coins: Optional[int] = Field(None, ge=0)
    is_tradeable: Optional[bool] = None


class ItemResponse(BaseModel):
    """Схема ответа предмета"""
    id: int
    name: str
    description: Optional[str] = None
    item_type: str
    rarity: str
    effect_type: Optional[str] = None
    effect_value: int
    effect_duration: int
    buy_price_coins: int
    buy_price_premium: int
    sell_price_coins: int
    icon_url: Optional[str] = None
    is_tradeable: bool
    is_consumable: bool
    max_stack: int
    is_food: bool
    is_potion: bool
    rarity_color: str

    model_config = ConfigDict(from_attributes=True)


class UseItemRequest(BaseModel):
    """Запрос использования предмета"""
    item_id: int
    pet_id: Optional[int] = None  # Для каких-то предметов нужен питомец
    quantity: int = Field(default=1, ge=1, le=10)


class UserInventoryResponse(BaseModel):
    """Схема инвентаря"""
    id: int
    user_id: int
    item_id: int
    quantity: int
    acquired_at: datetime
    expires_at: Optional[datetime] = None
    is_expired: bool

    model_config = ConfigDict(from_attributes=True)


class UserInventoryWithItem(UserInventoryResponse):
    """Инвентарь с информацией о предмете"""
    item: ItemResponse

    model_config = ConfigDict(from_attributes=True)


class InventoryListResponse(BaseModel):
    """Список предметов в инвентаре"""
    items: list[UserInventoryWithItem]
    total: int


# Alias для обратной совместимости
InventoryResponse = UserInventoryWithItem
