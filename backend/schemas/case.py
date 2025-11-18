from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime
from db.models.case import CaseRarity, CaseElement


# Case schemas
class CaseBase(BaseModel):
    name: str
    description: Optional[str] = None
    rarity: CaseRarity
    element: CaseElement
    drop_rates: Dict[str, int]  # {"common": 70, "rare": 25, ...}
    opening_time_seconds: int
    price_coins: int = 0
    price_premium: int = 0
    is_active: bool = True
    icon_url: Optional[str] = None


class CaseCreate(CaseBase):
    pass


class CaseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    drop_rates: Optional[Dict[str, int]] = None
    opening_time_seconds: Optional[int] = None
    price_coins: Optional[int] = None
    price_premium: Optional[int] = None
    is_active: Optional[bool] = None
    icon_url: Optional[str] = None


class CaseResponse(CaseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# UserCase schemas
class UserCaseBase(BaseModel):
    user_id: int
    case_id: int


class UserCaseCreate(BaseModel):
    case_id: int
    instant_unlock: bool = False  # For admin to instantly unlock


class UserCaseResponse(BaseModel):
    id: int
    user_id: int
    case_id: int
    is_unlocking: bool
    unlock_started_at: Optional[datetime]
    can_open_at: Optional[datetime]
    is_opened: bool
    opened_at: Optional[datetime]
    received_pet_id: Optional[int]
    received_coins: int
    received_experience: int
    created_at: datetime
    updated_at: datetime

    # Computed fields
    is_ready_to_open: bool = False
    time_remaining_seconds: int = 0

    # Case info
    case_name: Optional[str] = None
    case_rarity: Optional[str] = None
    case_element: Optional[str] = None
    case_icon_url: Optional[str] = None

    class Config:
        from_attributes = True


class StartUnlockRequest(BaseModel):
    user_case_id: int


class OpenCaseRequest(BaseModel):
    user_case_id: int


class OpenCaseResponse(BaseModel):
    success: bool
    message: str
    pet_id: Optional[int] = None
    pet_name: Optional[str] = None
    pet_rarity: Optional[str] = None
    coins_earned: int = 0
    experience_earned: int = 0


class SpeedUpCaseRequest(BaseModel):
    user_case_id: int


class SpeedUpCaseResponse(BaseModel):
    success: bool
    message: str
    premium_spent: int


# Admin schemas
class GiveCaseToUserRequest(BaseModel):
    user_id: int
    case_id: int
    quantity: int = Field(default=1, ge=1, le=100)
    instant_unlock: bool = False  # Admin can give instantly unlocked cases


class GiveCaseToUserResponse(BaseModel):
    success: bool
    message: str
    user_cases_given: int


# Purchase schemas
class PurchaseCaseRequest(BaseModel):
    user_id: int
    case_id: int
    quantity: int = Field(default=1, ge=1, le=10)


class PurchaseCaseResponse(BaseModel):
    success: bool
    message: str
    cases_purchased: int
    coins_spent: int
    new_balance: int
