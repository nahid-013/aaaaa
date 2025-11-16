from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from db.models.pet import Pet
from db.models.pet_species import PetSpecies
from db.models.user import User
from schemas.pet import PetCreate
from typing import Optional, List
from datetime import datetime, timedelta
import random


async def create_pet(db: AsyncSession, owner_id: int, pet: PetCreate, generation: int = 1) -> Pet:
    """Create a new pet"""
    # Get species to determine base stats
    from db.models.pet_species import PetSpecies
    result = await db.execute(select(PetSpecies).where(PetSpecies.id == pet.species_id))
    species = result.scalar_one_or_none()

    if not species:
        raise ValueError(f"Species with id {pet.species_id} not found")

    # Use species base stats
    db_pet = Pet(
        owner_id=owner_id,
        name=pet.name,
        species_id=pet.species_id,
        element_id=pet.element_id,
        generation=generation,
        strength=species.base_strength,
        stamina=species.base_stamina,
        speed=species.base_speed,
        max_health=species.base_health,
        health=float(species.base_health),
    )

    db.add(db_pet)
    await db.flush()

    # Reload with relationships eagerly loaded
    result = await db.execute(
        select(Pet)
        .options(selectinload(Pet.species), selectinload(Pet.element))
        .where(Pet.id == db_pet.id)
    )
    return result.scalar_one()


async def get_pet_by_id(db: AsyncSession, pet_id: int) -> Optional[Pet]:
    """Get pet by ID"""
    result = await db.execute(
        select(Pet)
        .options(selectinload(Pet.species), selectinload(Pet.element))
        .where(Pet.id == pet_id)
    )
    return result.scalar_one_or_none()


async def get_user_pets(db: AsyncSession, user_id: int) -> List[Pet]:
    """Get all pets owned by user"""
    result = await db.execute(
        select(Pet)
        .options(selectinload(Pet.species), selectinload(Pet.element))
        .where(Pet.owner_id == user_id)
    )
    return list(result.scalars().all())


async def feed_pet(db: AsyncSession, pet_id: int) -> Optional[Pet]:
    """Feed a pet"""
    pet = await get_pet_by_id(db, pet_id)
    if not pet:
        return None

    # Check cooldown (can feed every 2 hours)
    cooldown = timedelta(hours=2)
    if datetime.utcnow() - pet.last_fed < cooldown:
        return None

    # Increase satiety
    pet.satiety = min(100.0, pet.satiety + 30)
    pet.last_fed = datetime.utcnow()

    # Small mood boost
    pet.mood = min(100.0, pet.mood + 5)

    await db.flush()
    await db.refresh(pet)
    return pet


async def play_with_pet(db: AsyncSession, pet_id: int) -> Optional[Pet]:
    """Play with a pet"""
    pet = await get_pet_by_id(db, pet_id)
    if not pet:
        return None

    # Check cooldown (can play every hour)
    cooldown = timedelta(hours=1)
    if datetime.utcnow() - pet.last_played < cooldown:
        return None

    # Increase mood but decrease satiety
    pet.mood = min(100.0, pet.mood + 20)
    pet.satiety = max(0.0, pet.satiety - 10)
    pet.last_played = datetime.utcnow()

    await db.flush()
    await db.refresh(pet)
    return pet


async def heal_pet(db: AsyncSession, pet_id: int, amount: float = 50.0) -> Optional[Pet]:
    """Heal a pet (costs coins)"""
    pet = await get_pet_by_id(db, pet_id)
    if not pet:
        return None

    pet.health = min(100.0, pet.health + amount)

    await db.flush()
    await db.refresh(pet)
    return pet


async def add_pet_experience(db: AsyncSession, pet_id: int, amount: int) -> Optional[Pet]:
    """Add experience to pet and handle leveling"""
    pet = await get_pet_by_id(db, pet_id)
    if not pet:
        return None

    pet.experience += amount

    # Level up logic (50 XP per level)
    xp_for_next_level = pet.level * 50
    while pet.experience >= xp_for_next_level:
        pet.experience -= xp_for_next_level
        pet.level += 1

        # Stat increase on level up
        pet.strength += random.randint(1, 3)
        pet.stamina += random.randint(1, 3)
        pet.speed += random.randint(1, 3)

        # Can breed at level 10
        if pet.level >= 10:
            pet.can_breed = True

        xp_for_next_level = pet.level * 50

    await db.flush()
    await db.refresh(pet)
    return pet


async def update_pet_battle_stats(db: AsyncSession, pet_id: int, won: bool) -> Optional[Pet]:
    """Update pet battle statistics"""
    pet = await get_pet_by_id(db, pet_id)
    if not pet:
        return None

    pet.total_battles += 1
    if won:
        pet.wins += 1
    else:
        pet.losses += 1

    await db.flush()
    await db.refresh(pet)
    return pet


async def assign_pet_to_owner(db: AsyncSession, pet_id: int, new_owner_id: int) -> Optional[Pet]:
    """
    Assign an existing pet to a new owner (Admin only).
    Cannot assign pets that are in NFT format.
    """
    # Get the pet
    pet = await get_pet_by_id(db, pet_id)
    if not pet:
        raise ValueError(f"Pet with id {pet_id} not found")

    # Check if pet is in NFT format
    if pet.is_nft:
        raise ValueError("Cannot assign pet that is in NFT format. Pet must be unminted first.")

    # Verify new owner exists
    result = await db.execute(select(User).where(User.id == new_owner_id))
    new_owner = result.scalar_one_or_none()
    if not new_owner:
        raise ValueError(f"User with id {new_owner_id} not found")

    # Assign pet to new owner
    pet.owner_id = new_owner_id

    await db.flush()
    await db.refresh(pet)
    return pet


async def decay_pet_stats(db: AsyncSession) -> None:
    """Decay all pets' satiety and mood over time (run periodically)"""
    result = await db.execute(select(Pet))
    pets = result.scalars().all()

    for pet in pets:
        # Decay satiety (5 points per hour)
        hours_since_fed = (datetime.utcnow() - pet.last_fed).total_seconds() / 3600
        satiety_decay = hours_since_fed * 5
        pet.satiety = max(0.0, pet.satiety - satiety_decay)

        # Decay mood (3 points per hour)
        hours_since_played = (datetime.utcnow() - pet.last_played).total_seconds() / 3600
        mood_decay = hours_since_played * 3
        pet.mood = max(0.0, pet.mood - mood_decay)

        # Health decreases if satiety is too low
        if pet.satiety < 20:
            pet.health = max(0.0, pet.health - 2)

    await db.flush()
