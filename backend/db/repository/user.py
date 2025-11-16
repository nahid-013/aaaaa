from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models.user import User
from db.models.pet import Pet, PetElement, PetRarity
from schemas.user import UserCreate, UserUpdate
from typing import Optional
import random


async def create_user(db: AsyncSession, user: UserCreate) -> User:
    """Create a new user"""
    db_user = User(**user.model_dump())
    db.add(db_user)
    await db.flush()
    await db.refresh(db_user)

    return db_user


async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    """Get user by ID"""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_telegram_id(db: AsyncSession, telegram_id: int) -> Optional[User]:
    """Get user by Telegram ID"""
    result = await db.execute(select(User).where(User.telegram_id == telegram_id))
    return result.scalar_one_or_none()


async def update_user(db: AsyncSession, user_id: int, user_update: UserUpdate) -> Optional[User]:
    """Update user"""
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None

    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)

    await db.flush()
    await db.refresh(db_user)
    return db_user


async def add_coins(db: AsyncSession, user_id: int, amount: int) -> Optional[User]:
    """Add coins to user"""
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None

    db_user.coins += amount
    await db.flush()
    await db.refresh(db_user)
    return db_user


async def add_experience(db: AsyncSession, user_id: int, amount: int) -> Optional[User]:
    """Add experience to user and handle leveling"""
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None

    db_user.experience += amount

    # Level up logic (100 XP per level)
    xp_for_next_level = db_user.level * 100
    while db_user.experience >= xp_for_next_level:
        db_user.experience -= xp_for_next_level
        db_user.level += 1
        xp_for_next_level = db_user.level * 100

    await db.flush()
    await db.refresh(db_user)
    return db_user


async def link_wallet(db: AsyncSession, user_id: int, wallet_address: str) -> Optional[User]:
    """Link TON wallet to user account"""
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None

    db_user.ton_wallet_address = wallet_address
    await db.flush()
    await db.refresh(db_user)
    return db_user


async def unlink_wallet(db: AsyncSession, user_id: int) -> Optional[User]:
    """Unlink TON wallet from user account"""
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None

    db_user.ton_wallet_address = None
    await db.flush()
    await db.refresh(db_user)
    return db_user


async def add_ton_balance(db: AsyncSession, user_id: int, amount: float) -> Optional[User]:
    """Add TON balance to user (for tracking donations)"""
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None

    db_user.ton_balance += amount
    await db.flush()
    await db.refresh(db_user)
    return db_user
