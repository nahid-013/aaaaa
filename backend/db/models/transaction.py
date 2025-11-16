from sqlalchemy import Column, Integer, String, BigInteger, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base
from enum import Enum


class TransactionType(str, Enum):
    """Transaction types"""
    EARN = "earn"
    SPEND = "spend"
    BUY = "buy"
    SELL = "sell"
    TRADE = "trade"
    BURN = "burn"  # For token burning


class CurrencyType(str, Enum):
    """Currency types"""
    COINS = "coins"
    PREMIUM = "premium"
    TON = "ton"


class Transaction(Base):
    """Модель транзакций валют"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Тип транзакции
    transaction_type = Column(String(50), nullable=False, index=True)  # earn, spend, buy, sell, trade

    # Валюта
    currency_type = Column(String(20), nullable=False)  # coins, premium, ton
    amount = Column(BigInteger, nullable=False)
    balance_before = Column(BigInteger)
    balance_after = Column(BigInteger)

    # Причина
    reason = Column(String(100))  # quest_reward, case_purchase, upgrade_pet и т.д.
    reference_type = Column(String(50), nullable=True)  # quest, pet, item и т.д.
    reference_id = Column(Integer, nullable=True)

    created_at = Column(TIMESTAMP, server_default=func.now(), index=True)

    # Relationships
    user = relationship("User", back_populates="transactions")

    def __repr__(self):
        sign = "+" if self.transaction_type in ["earn", "buy"] else "-"
        return f"<Transaction {sign}{self.amount} {self.currency_type} - {self.reason}>"

    @classmethod
    def create_transaction(
        cls,
        user_id: int,
        transaction_type: str,
        currency_type: str,
        amount: int,
        balance_before: int,
        balance_after: int,
        reason: str = None,
        reference_type: str = None,
        reference_id: int = None
    ):
        """
        Фабричный метод для создания транзакции

        Args:
            user_id: ID пользователя
            transaction_type: Тип транзакции
            currency_type: Тип валюты
            amount: Сумма
            balance_before: Баланс до
            balance_after: Баланс после
            reason: Причина
            reference_type: Тип ссылки
            reference_id: ID ссылки

        Returns:
            Объект Transaction
        """
        return cls(
            user_id=user_id,
            transaction_type=transaction_type,
            currency_type=currency_type,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            reason=reason,
            reference_type=reference_type,
            reference_id=reference_id
        )
