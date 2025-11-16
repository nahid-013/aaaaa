"""
Case Opening Engine
Handles case opening logic, pet drops based on element and rarity
"""
import random
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models.case import Case, UserCase, CaseElement, CaseRarity
from db.models.pet import Pet
from db.models.pet_species import PetSpecies
from db.models.element import Element
from db.models.user import User
from schemas.pet import PetCreate
from db.repository import pet as pet_repo
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class CaseOpeningEngine:
    """Engine for opening cases and generating rewards"""

    @staticmethod
    async def open_case(
        db: AsyncSession,
        user_case: UserCase,
        user: User
    ) -> Tuple[Optional[Pet], int, int]:
        """
        Open a case and generate rewards

        Args:
            db: Database session
            user_case: The UserCase instance to open
            user: The user opening the case

        Returns:
            Tuple of (pet or None, coins_earned, experience_earned)
        """
        case = user_case.case

        # Determine pet rarity based on drop rates
        pet_rarity = CaseOpeningEngine._roll_pet_rarity(case.drop_rates)

        # Determine element
        element = await CaseOpeningEngine._get_element_for_case(db, case)

        # Get a random pet species of the determined rarity
        pet_species = await CaseOpeningEngine._get_random_species(db, pet_rarity)

        if not pet_species:
            logger.error(f"No species found for rarity {pet_rarity}")
            # Fallback to common rarity
            pet_species = await CaseOpeningEngine._get_random_species(db, "common")

        if not pet_species or not element:
            logger.error("Failed to get pet species or element")
            return None, 0, 0

        # Create the pet
        pet_name = f"{element.name} {pet_species.name}"
        pet_data = PetCreate(
            name=pet_name,
            species_id=pet_species.id,
            element_id=element.id
        )

        new_pet = await pet_repo.create_pet(db, user.id, pet_data, generation=1)

        # Calculate bonus rewards
        coins_earned = CaseOpeningEngine._calculate_coin_reward(case.rarity)
        experience_earned = CaseOpeningEngine._calculate_experience_reward(case.rarity)

        # Give rewards to user
        user.add_coins(coins_earned)
        user.add_experience(experience_earned)

        logger.info(f"User {user.id} opened {case.name} and received {new_pet.name} ({pet_rarity})")

        return new_pet, coins_earned, experience_earned

    @staticmethod
    def _roll_pet_rarity(drop_rates: dict) -> str:
        """Roll for pet rarity based on drop rates"""
        roll = random.randint(1, 100)
        cumulative = 0

        # Sort by rarity order: common -> mythic
        rarity_order = ["common", "rare", "epic", "legendary", "mythic"]

        for rarity in rarity_order:
            if rarity in drop_rates:
                cumulative += drop_rates[rarity]
                if roll <= cumulative:
                    return rarity

        # Fallback to common
        return "common"

    @staticmethod
    async def _get_element_for_case(db: AsyncSession, case: Case) -> Optional[Element]:
        """Get element based on case element type"""
        if case.element == CaseElement.RANDOM:
            # Random element
            result = await db.execute(select(Element))
            elements = list(result.scalars().all())
            if elements:
                return random.choice(elements)
        else:
            # Specific element
            result = await db.execute(
                select(Element).where(Element.name == case.element.value)
            )
            return result.scalar_one_or_none()

        return None

    @staticmethod
    async def _get_random_species(db: AsyncSession, rarity: str) -> Optional[PetSpecies]:
        """Get a random pet species of the specified rarity"""
        result = await db.execute(
            select(PetSpecies).where(PetSpecies.rarity == rarity)
        )
        species_list = list(result.scalars().all())

        if species_list:
            return random.choice(species_list)

        return None

    @staticmethod
    def _calculate_coin_reward(case_rarity: CaseRarity) -> int:
        """Calculate coin bonus based on case rarity"""
        coin_rewards = {
            CaseRarity.COMMON: random.randint(50, 100),
            CaseRarity.RARE: random.randint(100, 250),
            CaseRarity.EPIC: random.randint(250, 500),
            CaseRarity.LEGENDARY: random.randint(500, 1000),
            CaseRarity.MYTHIC: random.randint(1000, 2500),
        }
        return coin_rewards.get(case_rarity, 50)

    @staticmethod
    def _calculate_experience_reward(case_rarity: CaseRarity) -> int:
        """Calculate experience bonus based on case rarity"""
        exp_rewards = {
            CaseRarity.COMMON: random.randint(10, 25),
            CaseRarity.RARE: random.randint(25, 50),
            CaseRarity.EPIC: random.randint(50, 100),
            CaseRarity.LEGENDARY: random.randint(100, 200),
            CaseRarity.MYTHIC: random.randint(200, 500),
        }
        return exp_rewards.get(case_rarity, 10)

    @staticmethod
    def can_speed_up(user_case: UserCase) -> bool:
        """Check if case can be sped up (premium feature)"""
        if user_case.is_opened:
            return False
        if not user_case.is_unlocking:
            return False
        if user_case.is_ready_to_open:
            return False  # Already ready
        return True

    @staticmethod
    def get_speedup_cost(user_case: UserCase) -> int:
        """Calculate premium currency cost to instantly open a case"""
        time_remaining = user_case.time_remaining_seconds
        # 1 premium per 60 seconds, minimum 5
        cost = max(5, time_remaining // 60)
        return cost
