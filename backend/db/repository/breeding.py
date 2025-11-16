from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models.breeding import Breeding, BreedingStatus
from db.models.pet import Pet
from db.models.pet_species import PetSpecies
from typing import Optional
from datetime import datetime, timedelta


async def create_breeding(
    db: AsyncSession,
    owner_id: int,
    parent1_id: int,
    parent2_id: int
) -> Optional[Breeding]:
    """Create a new breeding - requires two identical level 10 pets"""
    # Validate parents
    parent1 = await db.execute(select(Pet).where(Pet.id == parent1_id))
    parent1 = parent1.scalar_one_or_none()

    parent2 = await db.execute(select(Pet).where(Pet.id == parent2_id))
    parent2 = parent2.scalar_one_or_none()

    if not parent1 or not parent2:
        return None

    # Check if parents are same owner
    if parent1.owner_id != owner_id or parent2.owner_id != owner_id:
        return None

    # Check level 10
    if parent1.level < 10 or parent2.level < 10:
        return None

    # Check if identical (same species, same element, same generation)
    if parent1.species_id != parent2.species_id:
        return None
    if parent1.element_id != parent2.element_id:
        return None
    if parent1.generation != parent2.generation:
        return None

    # Create breeding record
    breeding = Breeding(
        owner_id=owner_id,
        parent1_id=parent1_id,
        parent2_id=parent2_id,
        status=BreedingStatus.IN_PROGRESS
    )
    db.add(breeding)

    await db.flush()
    await db.refresh(breeding)
    return breeding


async def complete_breeding(db: AsyncSession, breeding_id: int) -> Optional[Breeding]:
    """Complete breeding - delete both parents and create offspring with generation +1"""
    breeding = await get_breeding_by_id(db, breeding_id)
    if not breeding or not breeding.is_ready:
        return None

    # Get parents
    parent1 = await db.execute(select(Pet).where(Pet.id == breeding.parent1_id))
    parent1 = parent1.scalar_one()

    parent2 = await db.execute(select(Pet).where(Pet.id == breeding.parent2_id))
    parent2 = parent2.scalar_one()

    # Get species info for base stats
    species_result = await db.execute(select(PetSpecies).where(PetSpecies.id == parent1.species_id))
    species = species_result.scalar_one()

    # Create offspring with generation +1, same species and element
    offspring_generation = parent1.generation + 1
    offspring_name = f"Gen{offspring_generation} {species.name}"

    offspring = Pet(
        name=offspring_name,
        species_id=parent1.species_id,
        element_id=parent1.element_id,
        owner_id=breeding.owner_id,
        generation=offspring_generation,
        parent1_id=parent1.id,
        parent2_id=parent2.id,
        # Use species base stats for the new generation
        strength=species.base_strength,
        stamina=species.base_stamina,
        speed=species.base_speed,
        max_health=species.base_health,
        health=float(species.base_health)
    )
    db.add(offspring)
    await db.flush()

    # Update breeding record
    breeding.offspring_id = offspring.id
    breeding.status = BreedingStatus.COMPLETED
    breeding.completed_at = datetime.utcnow()

    # DELETE both parents
    await db.delete(parent1)
    await db.delete(parent2)

    await db.flush()
    await db.refresh(breeding)
    return breeding


async def get_breeding_by_id(db: AsyncSession, breeding_id: int) -> Optional[Breeding]:
    """Get breeding by ID"""
    result = await db.execute(select(Breeding).where(Breeding.id == breeding_id))
    return result.scalar_one_or_none()


async def get_user_breedings(db: AsyncSession, user_id: int) -> list:
    """Get all breedings for a user"""
    result = await db.execute(
        select(Breeding)
        .where(Breeding.owner_id == user_id)
        .order_by(Breeding.created_at.desc())
    )
    return list(result.scalars().all())
