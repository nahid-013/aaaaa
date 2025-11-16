from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from db.models.solo_run import SoloRun
from db.models.pet import Pet
from db.repository import case as case_repo
from schemas.solo_run import SoloRunComplete
from typing import Optional, List
from datetime import datetime
import random


async def create_solo_run(db: AsyncSession, pet_id: int, user_id: int) -> SoloRun:
    """Create a new solo run session"""
    run = SoloRun(
        pet_id=pet_id,
        user_id=user_id,
        started_at=datetime.utcnow()
    )
    db.add(run)
    await db.flush()
    await db.refresh(run)
    return run


async def complete_solo_run(
    db: AsyncSession,
    run_id: int,
    completion_data: SoloRunComplete,
    pet: Pet
) -> Optional[SoloRun]:
    """Complete a solo run and calculate rewards"""
    result = await db.execute(select(SoloRun).where(SoloRun.id == run_id))
    run = result.scalar_one_or_none()

    if not run or run.completed_at is not None:
        return None

    # Update run metrics
    run.distance = completion_data.distance
    run.obstacles_cleared = completion_data.obstacles_cleared
    run.duration = completion_data.duration
    run.perfect_run = completion_data.perfect_run
    run.completed_at = datetime.utcnow()

    # Calculate rewards based on performance
    rewards = await calculate_rewards(
        db=db,
        distance=completion_data.distance,
        obstacles_cleared=completion_data.obstacles_cleared,
        perfect_run=completion_data.perfect_run,
        pet_level=pet.level,
        pet_rarity=pet.species.rarity if pet.species else "common",
        user_id=run.user_id
    )

    run.coins_earned = rewards["coins"]
    run.ton_earned = rewards["ton"]
    run.experience_earned = rewards["experience"]
    run.case_earned = rewards.get("user_case_id")

    await db.flush()
    await db.refresh(run)
    return run


async def calculate_rewards(
    db: AsyncSession,
    distance: float,
    obstacles_cleared: int,
    perfect_run: bool,
    pet_level: int,
    pet_rarity: str,
    user_id: int
) -> dict:
    """
    Calculate rewards based on run performance

    Reward formula:
    - Base coins: 10 per obstacle cleared + 1 per meter
    - Bonus for perfect run: +50%
    - Pet level multiplier: +5% per level
    - Rarity multiplier: common=1.0, rare=1.2, epic=1.5, legendary=2.0, mythic=3.0
    - TON reward: 0.1% chance per obstacle, increased with rarity
    - Experience: 5 per obstacle + distance/10
    - Cases: Random chance based on distance and obstacles
    """

    # Rarity multipliers
    rarity_multipliers = {
        "common": 1.0,
        "rare": 1.2,
        "epic": 1.5,
        "legendary": 2.0,
        "mythical": 3.0,
        "mythic": 3.0
    }
    rarity_mult = rarity_multipliers.get(pet_rarity.lower(), 1.0)

    # Base rewards
    base_coins = (obstacles_cleared * 10) + int(distance)
    level_multiplier = 1 + (pet_level * 0.05)

    # Apply multipliers
    coins = int(base_coins * level_multiplier * rarity_mult)

    # Perfect run bonus
    if perfect_run:
        coins = int(coins * 1.5)

    # TON reward chance (rare)
    ton_chance = 0.001 * obstacles_cleared * rarity_mult  # 0.1% per obstacle with rarity
    ton = 0.0
    if random.random() < ton_chance:
        ton = round(random.uniform(0.001, 0.01) * rarity_mult, 6)

    # Experience calculation
    experience = (obstacles_cleared * 5) + int(distance / 10)
    if perfect_run:
        experience = int(experience * 1.3)

    # Case reward - ALWAYS give a case after solo run
    # Better performance = higher chance for rarer cases
    user_case_id = None
    all_cases = await case_repo.get_all_cases(db, active_only=True)

    if all_cases:
        # Calculate performance score to influence case rarity
        performance_score = 0

        # Base score from obstacles (up to 50 points)
        performance_score += min(obstacles_cleared * 2, 50)

        # Perfect run bonus (30 points)
        if perfect_run:
            performance_score += 30

        # Distance bonus (up to 20 points)
        performance_score += min(distance / 50, 20)

        # Rarity multiplier bonus (up to 10 points)
        performance_score += min(rarity_mult * 5, 10)

        # Total max score: 110 points

        # Weight cases based on performance and rarity
        # Better performance = higher chance for rarer cases
        weighted_cases = []
        for case in all_cases:
            if case.rarity.value == "common":
                # Common cases: always available, but less likely with high performance
                weight = max(100 - performance_score, 20)
            elif case.rarity.value == "rare":
                # Rare cases: need ~30+ performance
                weight = max(20, performance_score - 20)
            elif case.rarity.value == "epic":
                # Epic cases: need ~50+ performance
                weight = max(5, performance_score - 40)
            elif case.rarity.value == "legendary":
                # Legendary cases: need ~70+ performance
                weight = max(2, performance_score - 60)
            elif case.rarity.value == "mythic":
                # Mythic cases: need ~90+ performance (perfect run + many obstacles)
                weight = max(1, performance_score - 85)
            else:
                weight = 50

            weighted_cases.extend([case] * int(weight))

        # Select a random case from weighted list
        if weighted_cases:
            selected_case = random.choice(weighted_cases)

            # Give the case to the user
            user_case = await case_repo.give_case_to_user(
                db=db,
                user_id=user_id,
                case_id=selected_case.id,
                instant_unlock=False  # They need to unlock it
            )
            user_case_id = user_case.id

    return {
        "coins": coins,
        "ton": ton,
        "experience": experience,
        "user_case_id": user_case_id
    }


async def get_run_by_id(db: AsyncSession, run_id: int) -> Optional[SoloRun]:
    """Get solo run by ID"""
    result = await db.execute(select(SoloRun).where(SoloRun.id == run_id))
    return result.scalar_one_or_none()


async def get_user_runs(
    db: AsyncSession,
    user_id: int,
    limit: int = 10,
    offset: int = 0
) -> List[SoloRun]:
    """Get user's solo runs history"""
    result = await db.execute(
        select(SoloRun)
        .where(SoloRun.user_id == user_id)
        .order_by(desc(SoloRun.started_at))
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def get_pet_runs(
    db: AsyncSession,
    pet_id: int,
    limit: int = 10
) -> List[SoloRun]:
    """Get runs for a specific pet"""
    result = await db.execute(
        select(SoloRun)
        .where(SoloRun.pet_id == pet_id)
        .order_by(desc(SoloRun.started_at))
        .limit(limit)
    )
    return list(result.scalars().all())
