from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models.reward import DailyReward
from db.models.pet import Pet, PetRarity
from typing import Optional
from datetime import date
import random


async def claim_daily_reward(
    db: AsyncSession,
    user_id: int,
    pet_id: Optional[int] = None
) -> Optional[tuple[DailyReward, dict]]:
    """Claim daily reward for user or pet"""
    today = date.today()

    # Get or create today's reward record
    result = await db.execute(
        select(DailyReward)
        .where(DailyReward.user_id == user_id)
        .where(DailyReward.reward_date == today)
    )
    reward_record = result.scalar_one_or_none()

    if not reward_record:
        reward_record = DailyReward(
            user_id=user_id,
            reward_date=today,
            total_claims_today=0
        )
        db.add(reward_record)
        await db.flush()

    # Check if can claim more
    if not reward_record.can_claim_more:
        return None

    # Calculate rewards
    base_coins = random.randint(10, 50)
    base_xp = random.randint(5, 20)
    ton_amount = 0.0

    # If claiming from a specific pet, factor in rarity
    if pet_id:
        pet_result = await db.execute(select(Pet).where(Pet.id == pet_id))
        pet = pet_result.scalar_one_or_none()

        if pet and pet.owner_id == user_id:
            # Bonus based on rarity
            rarity_multiplier = {
                PetRarity.COMMON: 1.0,
                PetRarity.RARE: 1.5,
                PetRarity.EPIC: 2.0,
                PetRarity.LEGENDARY: 3.0,
                PetRarity.MYTHICAL: 5.0
            }
            multiplier = rarity_multiplier[pet.rarity]

            base_coins = int(base_coins * multiplier)
            base_xp = int(base_xp * multiplier)

            # TON rewards for Legendary and Mythical
            if pet.rarity == PetRarity.LEGENDARY:
                if random.random() < 0.1:  # 10% chance
                    ton_amount = random.uniform(0.01, 0.05)
            elif pet.rarity == PetRarity.MYTHICAL:
                if random.random() < 0.3:  # 30% chance
                    ton_amount = random.uniform(0.05, 0.2)

            reward_record.pet_id = pet_id

    # Update reward record
    reward_record.coins_collected += base_coins
    reward_record.experience_collected += base_xp
    reward_record.ton_collected += ton_amount
    reward_record.total_claims_today += 1

    rewards = {
        "coins": base_coins,
        "experience": base_xp,
        "ton": round(ton_amount, 4)
    }

    await db.flush()
    await db.refresh(reward_record)

    return reward_record, rewards


async def get_user_daily_reward(db: AsyncSession, user_id: int) -> Optional[DailyReward]:
    """Get user's daily reward record for today"""
    today = date.today()
    result = await db.execute(
        select(DailyReward)
        .where(DailyReward.user_id == user_id)
        .where(DailyReward.reward_date == today)
    )
    return result.scalar_one_or_none()
