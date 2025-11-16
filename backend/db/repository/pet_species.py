from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from db.models.pet_species import PetSpecies


async def create_species(
    db: AsyncSession,
    name: str,
    element_id: int,
    rarity: str,
    base_strength: int,
    base_stamina: int,
    base_health: int,
    base_speed: int,
    **kwargs
) -> PetSpecies:
    """Создать вид питомца"""
    species = PetSpecies(
        name=name,
        element_id=element_id,
        rarity=rarity,
        base_strength=base_strength,
        base_stamina=base_stamina,
        base_health=base_health,
        base_speed=base_speed,
        **kwargs
    )
    db.add(species)
    await db.flush()
    await db.refresh(species)
    return species


async def get_species_by_id(db: AsyncSession, species_id: int) -> Optional[PetSpecies]:
    """Получить вид по ID"""
    result = await db.execute(select(PetSpecies).where(PetSpecies.id == species_id))
    return result.scalar_one_or_none()


async def get_species_by_name(db: AsyncSession, name: str) -> Optional[PetSpecies]:
    """Получить вид по имени"""
    result = await db.execute(select(PetSpecies).where(PetSpecies.name == name))
    return result.scalar_one_or_none()


async def get_all_species(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> List[PetSpecies]:
    """Получить все виды питомцев"""
    result = await db.execute(select(PetSpecies).offset(skip).limit(limit))
    return list(result.scalars().all())


async def get_species_by_element(db: AsyncSession, element_id: int) -> List[PetSpecies]:
    """Получить все виды определенной стихии"""
    result = await db.execute(
        select(PetSpecies).where(PetSpecies.element_id == element_id)
    )
    return list(result.scalars().all())


async def get_species_by_rarity(db: AsyncSession, rarity: str) -> List[PetSpecies]:
    """Получить виды по редкости"""
    result = await db.execute(
        select(PetSpecies).where(PetSpecies.rarity == rarity)
    )
    return list(result.scalars().all())


async def get_available_species(
    db: AsyncSession,
    min_level: int = 1
) -> List[PetSpecies]:
    """Получить доступные виды"""
    result = await db.execute(select(PetSpecies).limit(100))
    return list(result.scalars().all())
