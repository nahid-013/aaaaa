from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from db.models.quest import Quest, UserQuest


async def create_quest(
    db: AsyncSession,
    name: str,
    quest_type: str,
    description: str,
    goal_amount: int,
    **kwargs
) -> Quest:
    """Создать квест"""
    quest = Quest(
        name=name,
        quest_type=quest_type,
        description=description,
        goal_amount=goal_amount,
        **kwargs
    )
    db.add(quest)
    await db.flush()
    await db.refresh(quest)
    return quest


async def get_quest_by_id(db: AsyncSession, quest_id: int) -> Optional[Quest]:
    """Получить квест по ID"""
    result = await db.execute(select(Quest).where(Quest.id == quest_id))
    return result.scalar_one_or_none()


async def get_active_quests(db: AsyncSession) -> List[Quest]:
    """Получить активные квесты"""
    result = await db.execute(select(Quest).where(Quest.is_active == True))
    return list(result.scalars().all())


async def get_quests_by_type(db: AsyncSession, quest_type: str) -> List[Quest]:
    """Получить квесты по типу"""
    result = await db.execute(
        select(Quest).where(
            Quest.quest_type == quest_type,
            Quest.is_active == True
        )
    )
    return list(result.scalars().all())


async def get_available_quests(
    db: AsyncSession,
    user_level: int
) -> List[Quest]:
    """Получить доступные квесты для уровня игрока"""
    result = await db.execute(
        select(Quest).where(
            Quest.is_active == True,
            Quest.required_level <= user_level
        )
    )
    return list(result.scalars().all())


async def get_user_quests(
    db: AsyncSession,
    user_id: int,
    completed: Optional[bool] = None
) -> List[UserQuest]:
    """Получить квесты пользователя"""
    query = select(UserQuest).where(UserQuest.user_id == user_id)

    if completed is not None:
        query = query.where(UserQuest.is_completed == completed)

    result = await db.execute(query)
    return list(result.scalars().all())


async def get_user_quest(
    db: AsyncSession,
    user_id: int,
    quest_id: int
) -> Optional[UserQuest]:
    """Получить конкретный квест пользователя"""
    result = await db.execute(
        select(UserQuest).where(
            UserQuest.user_id == user_id,
            UserQuest.quest_id == quest_id
        )
    )
    return result.scalar_one_or_none()


async def start_quest(
    db: AsyncSession,
    user_id: int,
    quest_id: int
) -> Optional[UserQuest]:
    """Начать квест"""
    # Проверить, не начат ли уже
    existing = await get_user_quest(db, user_id, quest_id)
    if existing:
        return existing

    user_quest = UserQuest(
        user_id=user_id,
        quest_id=quest_id,
        progress=0,
        is_completed=False,
        is_claimed=False
    )
    db.add(user_quest)
    await db.flush()
    await db.refresh(user_quest)
    return user_quest


async def update_progress(
    db: AsyncSession,
    user_quest_id: int,
    progress: int
) -> Optional[UserQuest]:
    """Обновить прогресс квеста"""
    result = await db.execute(select(UserQuest).where(UserQuest.id == user_quest_id))
    user_quest = result.scalar_one_or_none()
    if not user_quest:
        return None

    user_quest.progress = progress

    # Проверить завершение
    if user_quest.quest and user_quest.progress >= user_quest.quest.goal_amount:
        user_quest.is_completed = True

    await db.flush()
    await db.refresh(user_quest)
    return user_quest


async def complete_quest(
    db: AsyncSession,
    user_quest_id: int
) -> bool:
    """Отметить квест как завершенный"""
    result = await db.execute(select(UserQuest).where(UserQuest.id == user_quest_id))
    user_quest = result.scalar_one_or_none()
    if not user_quest:
        return False

    user_quest.is_completed = True
    await db.flush()
    return True


async def claim_reward(
    db: AsyncSession,
    user_quest_id: int
) -> Optional[UserQuest]:
    """Забрать награду за квест"""
    result = await db.execute(select(UserQuest).where(UserQuest.id == user_quest_id))
    user_quest = result.scalar_one_or_none()
    if not user_quest or not user_quest.is_completed or user_quest.is_claimed:
        return None

    user_quest.is_claimed = True
    await db.flush()
    await db.refresh(user_quest)
    return user_quest
