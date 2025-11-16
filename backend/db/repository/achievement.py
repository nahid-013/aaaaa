from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from db.models.achievement import Achievement, UserAchievement


async def create_achievement(
    db: AsyncSession,
    name: str,
    achievement_type: str,
    description: str,
    goal_amount: int,
    **kwargs
) -> Achievement:
    """Создать достижение"""
    achievement = Achievement(
        name=name,
        achievement_type=achievement_type,
        description=description,
        goal_amount=goal_amount,
        **kwargs
    )
    db.add(achievement)
    await db.flush()
    await db.refresh(achievement)
    return achievement


async def get_achievement_by_id(db: AsyncSession, achievement_id: int) -> Optional[Achievement]:
    """Получить достижение по ID"""
    result = await db.execute(select(Achievement).where(Achievement.id == achievement_id))
    return result.scalar_one_or_none()


async def get_all_achievements(db: AsyncSession) -> List[Achievement]:
    """Получить все достижения"""
    result = await db.execute(select(Achievement))
    return list(result.scalars().all())


async def get_achievements_by_type(db: AsyncSession, achievement_type: str) -> List[Achievement]:
    """Получить достижения по типу"""
    result = await db.execute(
        select(Achievement).where(Achievement.achievement_type == achievement_type)
    )
    return list(result.scalars().all())


async def get_user_achievements(
    db: AsyncSession,
    user_id: int,
    unlocked_only: bool = False
) -> List[UserAchievement]:
    """Получить достижения пользователя"""
    query = select(UserAchievement).where(UserAchievement.user_id == user_id)

    if unlocked_only:
        query = query.where(UserAchievement.is_unlocked == True)

    result = await db.execute(query)
    return list(result.scalars().all())


async def get_user_achievement(
    db: AsyncSession,
    user_id: int,
    achievement_id: int
) -> Optional[UserAchievement]:
    """Получить конкретное достижение пользователя"""
    result = await db.execute(
        select(UserAchievement).where(
            UserAchievement.user_id == user_id,
            UserAchievement.achievement_id == achievement_id
        )
    )
    return result.scalar_one_or_none()


async def init_user_achievement(
    db: AsyncSession,
    user_id: int,
    achievement_id: int
) -> UserAchievement:
    """Инициализировать достижение для пользователя"""
    existing = await get_user_achievement(db, user_id, achievement_id)
    if existing:
        return existing

    user_achievement = UserAchievement(
        user_id=user_id,
        achievement_id=achievement_id,
        progress=0,
        is_unlocked=False,
        is_claimed=False
    )
    db.add(user_achievement)
    await db.flush()
    await db.refresh(user_achievement)
    return user_achievement


async def update_progress(
    db: AsyncSession,
    user_id: int,
    achievement_id: int,
    amount: int = 1
) -> Optional[UserAchievement]:
    """Обновить прогресс достижения"""
    user_achievement = await get_user_achievement(db, user_id, achievement_id)

    if not user_achievement:
        user_achievement = await init_user_achievement(db, user_id, achievement_id)

    user_achievement.update_progress(amount)
    await db.flush()
    await db.refresh(user_achievement)
    return user_achievement


async def unlock_achievement(
    db: AsyncSession,
    user_id: int,
    achievement_id: int
) -> Optional[UserAchievement]:
    """Разблокировать достижение"""
    user_achievement = await get_user_achievement(db, user_id, achievement_id)

    if not user_achievement:
        return None

    user_achievement.unlock()
    await db.flush()
    await db.refresh(user_achievement)
    return user_achievement


async def claim_achievement(
    db: AsyncSession,
    user_id: int,
    achievement_id: int
) -> Optional[dict]:
    """Забрать награду за достижение"""
    user_achievement = await get_user_achievement(db, user_id, achievement_id)

    if not user_achievement or not user_achievement.is_unlocked:
        return None

    rewards = user_achievement.claim()
    if rewards:
        await db.flush()

    return rewards


async def get_unclaimed_achievements(
    db: AsyncSession,
    user_id: int
) -> List[UserAchievement]:
    """Получить незабранные достижения"""
    result = await db.execute(
        select(UserAchievement).where(
            UserAchievement.user_id == user_id,
            UserAchievement.is_unlocked == True,
            UserAchievement.is_claimed == False
        )
    )
    return list(result.scalars().all())
