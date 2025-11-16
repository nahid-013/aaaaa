from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from datetime import datetime, date


class UserBase(BaseModel):
    """Базовая схема пользователя"""
    telegram_id: int
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

    @field_validator('telegram_id', mode='before')
    @classmethod
    def parse_telegram_id(cls, v):
        """Ensure telegram_id is properly parsed as integer"""
        if isinstance(v, str):
            # Remove any commas or spaces
            v = v.replace(',', '').replace(' ', '').strip()
        return int(v)


class UserCreate(UserBase):
    """Создание пользователя"""
    pass


class UserUpdate(BaseModel):
    """Обновление пользователя"""
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    ton_wallet_address: Optional[str] = None


class UserResponse(UserBase):
    """Ответ пользователя"""
    id: int

    # Currencies
    coins: int
    premium_currency: int
    ton_balance: float

    # Experience
    experience: int
    level: int

    # Energy
    energy: int
    max_energy: int

    # TON
    ton_wallet_address: Optional[str] = None

    # Premium
    is_premium: bool

    # Admin
    is_admin: bool

    # Referrals
    referral_code: Optional[str] = None
    referral_count: int
    referral_rewards: int

    # PvP
    total_battles: int
    total_wins: int
    rating: int
    win_rate: float

    # Daily
    last_daily_reward: Optional[date] = None

    # Timestamps
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserStats(BaseModel):
    """Статистика пользователя"""
    level: int
    experience: int
    total_battles: int
    total_wins: int
    win_rate: float
    rating: int
    total_pets: int
    total_nfts: int


class UserWallet(BaseModel):
    """Кошелек пользователя"""
    coins: int
    premium_currency: int
    ton_balance: float
    ton_wallet_address: Optional[str] = None


class ReferralInfo(BaseModel):
    """Реферальная информация"""
    referral_code: str
    referral_count: int
    referral_rewards: int


class WalletLinkRequest(BaseModel):
    """Request to link TON wallet"""
    wallet_address: str = Field(..., min_length=10, max_length=100)


class WalletUnlinkResponse(BaseModel):
    """Response after unlinking wallet"""
    success: bool
    message: str
    user: UserResponse


class DonationRequest(BaseModel):
    """Request to donate TON tokens"""
    amount: float = Field(..., gt=0, description="Amount of TON to donate")
    transaction_hash: Optional[str] = Field(None, description="TON blockchain transaction hash")


class DonationResponse(BaseModel):
    """Response after donation"""
    success: bool
    message: str
    amount: float
    new_balance: float
    transaction_id: Optional[int] = None


class StarterPetOption(BaseModel):
    """Вариант стартового питомца"""
    species_id: int
    species_name: str
    element_id: int
    element_name: str
    description: str
    image_url: Optional[str] = None
    base_stats: dict  # {"strength": 10, "stamina": 10, "speed": 10, "health": 100}

    model_config = ConfigDict(from_attributes=True)


class StarterPetsResponse(BaseModel):
    """Список доступных стартовых питомцев"""
    options: list[StarterPetOption]


class ChooseStarterRequest(BaseModel):
    """Запрос на выбор стартового питомца"""
    species_id: int
    element_id: int
    pet_name: str = Field(..., min_length=1, max_length=50)


class ChooseStarterResponse(BaseModel):
    """Ответ после выбора стартового питомца"""
    success: bool
    message: str
    pet_id: int
    pet_name: str
