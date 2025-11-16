from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class TransactionResponse(BaseModel):
    """Ответ транзакции"""
    id: int
    user_id: int
    transaction_type: str  # earn, spend, buy, sell, trade
    currency_type: str  # coins, premium, ton
    amount: int
    balance_before: int
    balance_after: int
    reason: Optional[str] = None
    reference_type: Optional[str] = None
    reference_id: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransactionListResponse(BaseModel):
    """Список транзакций"""
    transactions: list[TransactionResponse]
    total: int
    page: int
    page_size: int


class TransactionFilter(BaseModel):
    """Фильтр транзакций"""
    transaction_type: Optional[str] = Field(None, pattern="^(earn|spend|buy|sell|trade)$")
    currency_type: Optional[str] = Field(None, pattern="^(coins|premium|ton)$")
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
