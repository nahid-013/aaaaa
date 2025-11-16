"""
Database seeding script for initial game data
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import engine
from db.models.element import Element
from db.models.pet_species import PetSpecies


async def seed_elements(db: AsyncSession):
    """Seed elements with their relationships"""
    # Fire > Earth > Air > Water > Fire (cycle)
    elements_data = [
        {"id": 1, "name": "Fire", "description": "Powerful and destructive element"},
        {"id": 2, "name": "Water", "description": "Fluid and adaptive element"},
        {"id": 3, "name": "Earth", "description": "Solid and resilient element"},
        {"id": 4, "name": "Air", "description": "Swift and elusive element"},
        {"id": 5, "name": "Ether", "description": "Mystical and balanced element"},
    ]

    # Create elements first
    for elem_data in elements_data:
        elem = Element(**elem_data)
        db.add(elem)
    await db.flush()

    # Set up relationships: Fire > Earth > Air > Water > Fire
    from sqlalchemy import select
    result = await db.execute(select(Element))
    elements = {e.name: e for e in result.scalars().all()}

    elements["Fire"].strong_against_id = 3  # Fire > Earth
    elements["Fire"].weak_against_id = 2    # Fire < Water

    elements["Water"].strong_against_id = 1  # Water > Fire
    elements["Water"].weak_against_id = 4    # Water < Air

    elements["Earth"].strong_against_id = 4  # Earth > Air
    elements["Earth"].weak_against_id = 1    # Earth < Fire

    elements["Air"].strong_against_id = 2    # Air > Water
    elements["Air"].weak_against_id = 3      # Air < Earth

    # Ether is neutral (no advantages)

    await db.commit()
    print("✓ Seeded 5 elements")


async def seed_pet_species(db: AsyncSession):
    """Seed pet species (element is now assigned to individual pets, not species)"""
    species_data = [
        # Fire species
        {
            "name": "Phoenix", "rarity": "legendary",
            "description": "A mythical bird of flame",
            "base_strength": 90, "base_stamina": 70, "base_health": 100, "base_speed": 85,
            "strength_growth": 5, "stamina_growth": 3, "health_growth": 5, "speed_growth": 4
        },
        {
            "name": "Salamander", "rarity": "rare",
            "description": "A fire-dwelling lizard",
            "base_strength": 70, "base_stamina": 60, "base_health": 80, "base_speed": 65,
            "strength_growth": 4, "stamina_growth": 3, "health_growth": 4, "speed_growth": 3
        },
        {
            "name": "Ember Cat", "rarity": "common",
            "description": "A small feline with a warm, glowing tail",
            "base_strength": 55, "base_stamina": 60, "base_health": 75, "base_speed": 70,
            "strength_growth": 3, "stamina_growth": 3, "health_growth": 4, "speed_growth": 4
        },
        # Water species
        {
            "name": "Leviathan", "rarity": "legendary",
            "description": "A massive sea serpent",
            "base_strength": 85, "base_stamina": 90, "base_health": 110, "base_speed": 70,
            "strength_growth": 4, "stamina_growth": 5, "health_growth": 6, "speed_growth": 3
        },
        {
            "name": "Kappa", "rarity": "common",
            "description": "A mischievous water sprite",
            "base_strength": 50, "base_stamina": 65, "base_health": 70, "base_speed": 60,
            "strength_growth": 3, "stamina_growth": 4, "health_growth": 3, "speed_growth": 3
        },
        # Earth species
        {
            "name": "Golem", "rarity": "epic",
            "description": "A stone giant",
            "base_strength": 95, "base_stamina": 80, "base_health": 120, "base_speed": 40,
            "strength_growth": 5, "stamina_growth": 4, "health_growth": 6, "speed_growth": 2
        },
        {
            "name": "Tortoise", "rarity": "common",
            "description": "A slow but sturdy creature",
            "base_strength": 55, "base_stamina": 70, "base_health": 90, "base_speed": 35,
            "strength_growth": 3, "stamina_growth": 4, "health_growth": 5, "speed_growth": 1
        },
        # Air species
        {
            "name": "Griffin", "rarity": "epic",
            "description": "A majestic winged beast",
            "base_strength": 80, "base_stamina": 75, "base_health": 90, "base_speed": 95,
            "strength_growth": 4, "stamina_growth": 4, "health_growth": 4, "speed_growth": 5
        },
        {
            "name": "Sylph", "rarity": "rare",
            "description": "An air spirit",
            "base_strength": 60, "base_stamina": 65, "base_health": 70, "base_speed": 90,
            "strength_growth": 3, "stamina_growth": 3, "health_growth": 3, "speed_growth": 5
        },
        {
            "name": "Sky Sparrow", "rarity": "common",
            "description": "A swift bird that rides the wind currents",
            "base_strength": 45, "base_stamina": 55, "base_health": 65, "base_speed": 85,
            "strength_growth": 2, "stamina_growth": 3, "health_growth": 3, "speed_growth": 5
        },
        # Ether species
        {
            "name": "Celestial", "rarity": "mythical",
            "description": "A being from beyond",
            "base_strength": 100, "base_stamina": 100, "base_health": 100, "base_speed": 100,
            "strength_growth": 5, "stamina_growth": 5, "health_growth": 5, "speed_growth": 5
        },
    ]

    for species in species_data:
        pet_species = PetSpecies(**species)
        db.add(pet_species)

    await db.commit()
    print(f"✓ Seeded {len(species_data)} pet species")


async def main():
    """Main seeding function"""
    async with AsyncSession(engine) as db:
        print("Starting database seed...")
        await seed_elements(db)
        await seed_pet_species(db)
        print("✓ Database seeding complete!")


if __name__ == "__main__":
    asyncio.run(main())
