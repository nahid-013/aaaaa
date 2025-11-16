"""
Seed script to create initial cases in the database
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from db.models.case import Case, CaseRarity, CaseElement
from core.config import settings

async def seed_cases():
    """Create initial case types"""
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Check if cases already exist
        from sqlalchemy import select
        result = await session.execute(select(Case))
        existing_cases = result.scalars().all()

        if existing_cases:
            print(f"Cases already exist: {len(existing_cases)} cases found")
            return

        # Create cases for each element and rarity combination
        cases_data = [
            # Common cases
            {
                "name": "Common Fire Case",
                "description": "A basic fire-element case",
                "rarity": CaseRarity.COMMON,
                "element": CaseElement.FIRE,
                "drop_rates": {
                    "common": 60,
                    "rare": 25,
                    "epic": 10,
                    "legendary": 4,
                    "mythic": 1
                },
                "price_coins": 50,
                "opening_time_seconds": 60
            },
            {
                "name": "Common Water Case",
                "description": "A basic water-element case",
                "rarity": CaseRarity.COMMON,
                "element": CaseElement.WATER,
                "drop_rates": {
                    "common": 60,
                    "rare": 25,
                    "epic": 10,
                    "legendary": 4,
                    "mythic": 1
                },
                "price_coins": 50,
                "opening_time_seconds": 60
            },
            {
                "name": "Common Air Case",
                "description": "A basic air-element case",
                "rarity": CaseRarity.COMMON,
                "element": CaseElement.AIR,
                "drop_rates": {
                    "common": 60,
                    "rare": 25,
                    "epic": 10,
                    "legendary": 4,
                    "mythic": 1
                },
                "price_coins": 50,
                "opening_time_seconds": 60
            },
            # Rare cases
            {
                "name": "Rare Ether Case",
                "description": "A rare mystical ether case",
                "rarity": CaseRarity.RARE,
                "element": CaseElement.ETHER,
                "drop_rates": {
                    "common": 40,
                    "rare": 35,
                    "epic": 15,
                    "legendary": 8,
                    "mythic": 2
                },
                "price_coins": 100,
                "opening_time_seconds": 300
            },
            # Epic cases
            {
                "name": "Epic Random Case",
                "description": "An epic case with random element",
                "rarity": CaseRarity.EPIC,
                "element": CaseElement.RANDOM,
                "drop_rates": {
                    "common": 20,
                    "rare": 40,
                    "epic": 25,
                    "legendary": 12,
                    "mythic": 3
                },
                "price_coins": 200,
                "opening_time_seconds": 1800
            },
            # Legendary case
            {
                "name": "Legendary Mystery Case",
                "description": "A legendary case with amazing rewards",
                "rarity": CaseRarity.LEGENDARY,
                "element": CaseElement.RANDOM,
                "drop_rates": {
                    "common": 5,
                    "rare": 25,
                    "epic": 35,
                    "legendary": 25,
                    "mythic": 10
                },
                "price_coins": 500,
                "opening_time_seconds": 3600
            },
            # Mythic case
            {
                "name": "Mythic Divine Case",
                "description": "The rarest and most powerful case",
                "rarity": CaseRarity.MYTHIC,
                "element": CaseElement.RANDOM,
                "drop_rates": {
                    "common": 0,
                    "rare": 10,
                    "epic": 30,
                    "legendary": 35,
                    "mythic": 25
                },
                "price_coins": 1000,
                "opening_time_seconds": 21600
            }
        ]

        # Create cases
        for case_data in cases_data:
            case = Case(**case_data)
            session.add(case)
            print(f"Created case: {case.name}")

        await session.commit()
        print(f"Successfully created {len(cases_data)} cases!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_cases())
