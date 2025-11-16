from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from db.models.element import Element


async def create_element(
    db: AsyncSession,
    name: str,
    description: str,
    strong_against_id: Optional[int] = None,
    weak_against_id: Optional[int] = None
) -> Element:
    """Создать стихию"""
    element = Element(
        name=name,
        description=description,
        strong_against_id=strong_against_id,
        weak_against_id=weak_against_id
    )
    db.add(element)
    await db.flush()
    await db.refresh(element)
    return element


async def get_element_by_id(db: AsyncSession, element_id: int) -> Optional[Element]:
    """Получить стихию по ID"""
    result = await db.execute(select(Element).where(Element.id == element_id))
    return result.scalar_one_or_none()


async def get_element_by_name(db: AsyncSession, name: str) -> Optional[Element]:
    """Получить стихию по имени"""
    result = await db.execute(select(Element).where(Element.name == name))
    return result.scalar_one_or_none()


async def get_all_elements(db: AsyncSession) -> List[Element]:
    """Получить все стихии"""
    result = await db.execute(select(Element))
    return list(result.scalars().all())


async def get_active_season_elements(db: AsyncSession) -> List[Element]:
    """Получить стихии с активным сезонным бонусом"""
    result = await db.execute(
        select(Element).where(Element.is_season_boosted == True)
    )
    return list(result.scalars().all())


async def activate_season(
    db: AsyncSession,
    element_id: int,
    multiplier: float,
    start_date,
    end_date
) -> Optional[Element]:
    """Активировать сезонный бонус для стихии"""
    element = await get_element_by_id(db, element_id)
    if not element:
        return None

    element.is_season_boosted = True
    element.season_boost_multiplier = multiplier
    element.season_start = start_date
    element.season_end = end_date

    await db.flush()
    await db.refresh(element)
    return element


async def deactivate_season(db: AsyncSession, element_id: int) -> Optional[Element]:
    """Деактивировать сезонный бонус"""
    element = await get_element_by_id(db, element_id)
    if not element:
        return None

    element.is_season_boosted = False
    element.season_boost_multiplier = 1.0
    element.season_start = None
    element.season_end = None

    await db.flush()
    await db.refresh(element)
    return element


async def update_element(
    db: AsyncSession,
    element_id: int,
    **kwargs
) -> Optional[Element]:
    """Обновить стихию"""
    element = await get_element_by_id(db, element_id)
    if not element:
        return None

    for key, value in kwargs.items():
        if hasattr(element, key):
            setattr(element, key, value)

    await db.flush()
    await db.refresh(element)
    return element
