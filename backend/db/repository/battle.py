from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.models.battle import Battle, BattleStatus, BattleParticipant
from db.models.pet import Pet
from typing import List, Optional
import random


async def create_battle(
    db: AsyncSession,
    initiator_id: int,
    initiator_pet_ids: List[int],
    defender_id: Optional[int] = None,
    defender_pet_ids: Optional[List[int]] = None
) -> Battle:
    """Create a new battle"""
    battle = Battle(
        initiator_id=initiator_id,
        defender_id=defender_id,
        status=BattleStatus.PENDING
    )
    db.add(battle)
    await db.flush()

    # Add initiator's pets
    for position, pet_id in enumerate(initiator_pet_ids, start=1):
        participant = BattleParticipant(
            battle_id=battle.id,
            pet_id=pet_id,
            user_id=initiator_id,
            position=position
        )
        db.add(participant)

    # Add defender's pets if provided
    if defender_id and defender_pet_ids:
        for position, pet_id in enumerate(defender_pet_ids, start=1):
            participant = BattleParticipant(
                battle_id=battle.id,
                pet_id=pet_id,
                user_id=defender_id,
                position=position
            )
            db.add(participant)

    await db.flush()
    await db.refresh(battle)
    return battle


async def execute_battle(db: AsyncSession, battle_id: int) -> Battle:
    """Execute battle logic and determine winner"""
    battle = await get_battle_by_id(db, battle_id)
    if not battle or battle.status != BattleStatus.PENDING:
        return None

    battle.status = BattleStatus.ONGOING

    # Get participants
    result = await db.execute(
        select(BattleParticipant)
        .where(BattleParticipant.battle_id == battle_id)
    )
    participants = list(result.scalars().all())

    # Separate teams
    team1 = [p for p in participants if p.user_id == battle.initiator_id]
    team2 = [p for p in participants if p.user_id == battle.defender_id]

    # Load pets for each participant
    battle_log = []

    # Calculate team power
    team1_power = 0
    team2_power = 0

    for p in team1:
        pet_result = await db.execute(select(Pet).where(Pet.id == p.pet_id))
        pet = pet_result.scalar_one()
        team1_power += pet.power_level

    for p in team2:
        pet_result = await db.execute(select(Pet).where(Pet.id == p.pet_id))
        pet = pet_result.scalar_one()
        team2_power += pet.power_level

    # Simple battle logic with randomness
    team1_roll = team1_power * random.uniform(0.8, 1.2)
    team2_roll = team2_power * random.uniform(0.8, 1.2)

    if team1_roll > team2_roll:
        battle.winner_id = battle.initiator_id
        winner_team = team1
        loser_team = team2
    else:
        battle.winner_id = battle.defender_id
        winner_team = team2
        loser_team = team1

    # Set rewards
    base_coins = 50
    base_xp = 30

    battle.coins_reward = base_coins + random.randint(10, 50)
    battle.experience_reward = base_xp + random.randint(10, 30)

    # Small chance for TON reward
    if random.random() < 0.05:  # 5% chance
        battle.ton_reward = random.randint(1, 5)

    battle.status = BattleStatus.COMPLETED
    battle.battle_log = {
        "team1_power": team1_power,
        "team2_power": team2_power,
        "team1_roll": team1_roll,
        "team2_roll": team2_roll,
        "winner": "team1" if battle.winner_id == battle.initiator_id else "team2"
    }

    # Update participant stats
    for p in winner_team:
        p.damage_dealt = random.randint(50, 150)
        p.damage_taken = random.randint(20, 80)

    for p in loser_team:
        p.damage_dealt = random.randint(20, 80)
        p.damage_taken = random.randint(80, 150)
        if random.random() < 0.3:  # 30% chance to be defeated
            p.is_alive = False

    await db.flush()
    await db.refresh(battle)
    return battle


async def get_battle_by_id(db: AsyncSession, battle_id: int) -> Optional[Battle]:
    """Get battle by ID"""
    result = await db.execute(select(Battle).where(Battle.id == battle_id))
    return result.scalar_one_or_none()


async def get_user_battles(db: AsyncSession, user_id: int, limit: int = 10) -> List[Battle]:
    """Get user's recent battles"""
    result = await db.execute(
        select(Battle)
        .where((Battle.initiator_id == user_id) | (Battle.defender_id == user_id))
        .order_by(Battle.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())
