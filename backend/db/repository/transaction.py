from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List
from datetime import datetime
from db.models.transaction import Transaction


async def log_transaction(
    db: AsyncSession,
    user_id: int,
    transaction_type: str,
    currency_type: str,
    amount: int,
    balance_before: int,
    balance_after: int,
    reason: Optional[str] = None,
    reference_type: Optional[str] = None,
    reference_id: Optional[int] = None
) -> Transaction:
    """Записать транзакцию"""
    transaction = Transaction(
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
    db.add(transaction)
    await db.flush()
    await db.refresh(transaction)
    return transaction


async def get_transaction_by_id(
    db: AsyncSession,
    transaction_id: int
) -> Optional[Transaction]:
    """Получить транзакцию по ID"""
    result = await db.execute(select(Transaction).where(Transaction.id == transaction_id))
    return result.scalar_one_or_none()


async def get_user_transactions(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> List[Transaction]:
    """Получить транзакции пользователя"""
    result = await db.execute(
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_transactions_by_type(
    db: AsyncSession,
    user_id: int,
    transaction_type: str,
    skip: int = 0,
    limit: int = 100
) -> List[Transaction]:
    """Получить транзакции по типу"""
    result = await db.execute(
        select(Transaction)
        .where(
            Transaction.user_id == user_id,
            Transaction.transaction_type == transaction_type
        )
        .order_by(Transaction.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_transactions_by_currency(
    db: AsyncSession,
    user_id: int,
    currency_type: str,
    skip: int = 0,
    limit: int = 100
) -> List[Transaction]:
    """Получить транзакции по валюте"""
    result = await db.execute(
        select(Transaction)
        .where(
            Transaction.user_id == user_id,
            Transaction.currency_type == currency_type
        )
        .order_by(Transaction.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_transactions_by_date_range(
    db: AsyncSession,
    user_id: int,
    date_from: datetime,
    date_to: datetime
) -> List[Transaction]:
    """Получить транзакции за период"""
    result = await db.execute(
        select(Transaction)
        .where(
            Transaction.user_id == user_id,
            Transaction.created_at >= date_from,
            Transaction.created_at <= date_to
        )
        .order_by(Transaction.created_at.desc())
    )
    return list(result.scalars().all())


async def get_balance_history(
    db: AsyncSession,
    user_id: int,
    currency_type: str = "coins",
    limit: int = 50
) -> List[Transaction]:
    """Получить историю баланса"""
    result = await db.execute(
        select(Transaction)
        .where(
            Transaction.user_id == user_id,
            Transaction.currency_type == currency_type
        )
        .order_by(Transaction.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def count_user_transactions(
    db: AsyncSession,
    user_id: int,
    transaction_type: Optional[str] = None
) -> int:
    """Подсчитать количество транзакций"""
    query = select(func.count()).select_from(Transaction).where(Transaction.user_id == user_id)

    if transaction_type:
        query = query.where(Transaction.transaction_type == transaction_type)

    result = await db.execute(query)
    return result.scalar_one()
