from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import reward as reward_repo
from db.repository import user as user_repo
from schemas.reward import DailyRewardClaim, DailyRewardResponse, RewardSummary

router = APIRouter()


@router.post("/claim", response_model=RewardSummary)
async def claim_reward(
    user_id: int,
    claim: DailyRewardClaim,
    db: AsyncSession = Depends(get_db)
):
    """Claim daily reward"""
    # Verify user exists
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Claim reward
    result = await reward_repo.claim_daily_reward(db, user_id, claim.pet_id)

    if not result:
        raise HTTPException(
            status_code=400,
            detail="Cannot claim more rewards today. Max 20 claims per day."
        )

    reward_record, rewards = result

    # Add rewards to user
    await user_repo.add_coins(db, user_id, rewards["coins"])
    await user_repo.add_experience(db, user_id, rewards["experience"])

    if rewards["ton"] > 0:
        user.ton_balance += rewards["ton"]

    await db.commit()

    return RewardSummary(
        coins=rewards["coins"],
        experience=rewards["experience"],
        ton=rewards["ton"],
        message=f"Claimed {rewards['coins']} coins, {rewards['experience']} XP" +
                (f", and {rewards['ton']} TON!" if rewards["ton"] > 0 else "!")
    )


@router.get("/today/{user_id}", response_model=DailyRewardResponse)
async def get_today_rewards(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get today's reward status for user"""
    reward = await reward_repo.get_user_daily_reward(db, user_id)

    if not reward:
        # Create default response if no rewards claimed yet
        from datetime import date
        return DailyRewardResponse(
            id=0,
            user_id=user_id,
            pet_id=None,
            reward_date=date.today(),
            coins_collected=0,
            experience_collected=0,
            ton_collected=0.0,
            total_claims_today=0,
            max_claims_per_day=20,
            can_claim_more=True
        )

    return reward
