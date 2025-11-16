from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from datetime import datetime, timedelta
from db.models.farming import FarmMission, ActiveFarming


async def create_mission(
    db: AsyncSession,
    name: str,
    description: str,
    duration_minutes: int,
    base_coins: int,
    base_experience: int,
    **kwargs
) -> FarmMission:
    """Создать фарм-миссию"""
    mission = FarmMission(
        name=name,
        description=description,
        duration_minutes=duration_minutes,
        base_coins=base_coins,
        base_experience=base_experience,
        **kwargs
    )
    db.add(mission)
    await db.flush()
    await db.refresh(mission)
    return mission


async def get_mission_by_id(db: AsyncSession, mission_id: int) -> Optional[FarmMission]:
    """Получить миссию по ID"""
    result = await db.execute(select(FarmMission).where(FarmMission.id == mission_id))
    return result.scalar_one_or_none()


async def get_active_missions(db: AsyncSession) -> List[FarmMission]:
    """Получить активные миссии"""
    result = await db.execute(select(FarmMission).where(FarmMission.is_active == True))
    return list(result.scalars().all())


async def get_user_active_farming(
    db: AsyncSession,
    user_id: int
) -> List[ActiveFarming]:
    """Получить активные фарм-сессии пользователя"""
    result = await db.execute(
        select(ActiveFarming).where(
            ActiveFarming.user_id == user_id,
            ActiveFarming.is_claimed == False
        )
    )
    return list(result.scalars().all())


async def start_farming(
    db: AsyncSession,
    user_id: int,
    pet_id: int,
    mission_id: int,
    estimated_coins: int,
    estimated_experience: int
) -> Optional[ActiveFarming]:
    """Начать фарм"""
    mission = await get_mission_by_id(db, mission_id)
    if not mission:
        return None

    ends_at = datetime.utcnow() + timedelta(minutes=mission.duration_minutes)

    farming = ActiveFarming(
        user_id=user_id,
        pet_id=pet_id,
        mission_id=mission_id,
        ends_at=ends_at,
        estimated_coins=estimated_coins,
        estimated_experience=estimated_experience
    )
    db.add(farming)
    await db.flush()
    await db.refresh(farming)
    return farming


async def get_farming_by_id(
    db: AsyncSession,
    farming_id: int
) -> Optional[ActiveFarming]:
    """Получить фарм-сессию по ID"""
    result = await db.execute(select(ActiveFarming).where(ActiveFarming.id == farming_id))
    return result.scalar_one_or_none()


async def check_farming_complete(
    db: AsyncSession,
    farming_id: int
) -> bool:
    """Проверить, завершена ли фарм-сессия"""
    farming = await get_farming_by_id(db, farming_id)
    if not farming:
        return False

    return farming.is_ready


async def claim_farming_reward(
    db: AsyncSession,
    farming_id: int
) -> Optional[dict]:
    """Забрать награду с фарма"""
    farming = await get_farming_by_id(db, farming_id)
    if not farming or not farming.is_ready or farming.is_claimed:
        return None

    rewards = farming.claim_rewards()
    await db.flush()
    return rewards


async def cancel_farming(
    db: AsyncSession,
    farming_id: int
) -> bool:
    """Отменить фарм"""
    farming = await get_farming_by_id(db, farming_id)
    if not farming or farming.is_claimed:
        return False

    await db.delete(farming)
    await db.flush()
    return True


async def get_completed_farming(
    db: AsyncSession,
    user_id: int
) -> List[ActiveFarming]:
    """Получить завершенные фарм-сессии"""
    now = datetime.utcnow()
    result = await db.execute(
        select(ActiveFarming).where(
            ActiveFarming.user_id == user_id,
            ActiveFarming.ends_at <= now,
            ActiveFarming.is_claimed == False
        )
    )
    return list(result.scalars().all())
