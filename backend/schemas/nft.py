from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from decimal import Decimal


class NFTBase(BaseModel):
    """Базовая схема NFT"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    metadata_uri: Optional[str] = None
    image_url: Optional[str] = None


class NFTCreate(NFTBase):
    """Создание NFT"""
    pet_id: int


class NFTMintRequest(BaseModel):
    """Запрос на минтинг NFT"""
    pet_id: int
    metadata_uri: Optional[str] = None


class NFTListForSale(BaseModel):
    """Выставить NFT на продажу"""
    price_ton: Decimal = Field(..., ge=0.01)


class NFTBuyRequest(BaseModel):
    """Купить NFT"""
    nft_id: int


class NFTTransferRequest(BaseModel):
    """Передать NFT"""
    nft_id: int
    to_user_id: int
    transfer_type: str = Field(default="gift", pattern="^(sale|gift|trade)$")
    price_ton: Optional[Decimal] = Field(None, ge=0)


class NFTResponse(BaseModel):
    """Схема ответа NFT"""
    id: int
    user_id: int
    pet_id: Optional[int] = None
    token_id: str
    contract_address: str
    blockchain_network: str
    metadata_uri: Optional[str] = None
    image_url: Optional[str] = None
    name: str
    description: Optional[str] = None
    attributes: Optional[dict] = None

    # Bonuses
    farm_speed_multiplier: float
    rare_drop_chance_boost: float
    max_energy_boost: int
    total_multiplier: float

    # Marketplace
    is_listed_for_sale: bool
    sale_price_ton: Optional[Decimal] = None

    # Timestamps
    minted_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NFTMarketplaceListingResponse(BaseModel):
    """Схема листинга NFT"""
    id: int
    seller_id: int
    nft_id: int
    price_ton: Decimal
    status: str
    listed_at: datetime
    sold_at: Optional[datetime] = None
    buyer_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class NFTMarketplaceListingWithNFT(NFTMarketplaceListingResponse):
    """Листинг с информацией об NFT"""
    nft: NFTResponse

    model_config = ConfigDict(from_attributes=True)


# Alias для обратной совместимости
NFTMarketplaceResponse = NFTMarketplaceListingResponse


class NFTTransferResponse(BaseModel):
    """История передачи NFT"""
    id: int
    nft_id: int
    from_user_id: int
    to_user_id: int
    transfer_type: str
    price_ton: Optional[Decimal] = None
    tx_hash: Optional[str] = None
    transferred_at: datetime

    model_config = ConfigDict(from_attributes=True)
