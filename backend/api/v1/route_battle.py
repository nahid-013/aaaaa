from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import battle as battle_repo
from db.repository import pet as pet_repo
from db.repository import user as user_repo
from schemas.battle import BattleCreate, BattleResponse
from typing import List
import random

router = APIRouter()


@router.post("/", response_model=BattleResponse)
async def create_battle(
    battle: BattleCreate,
    initiator_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Create and execute a new battle"""
    # Validate initiator exists
    initiator = await user_repo.get_user_by_id(db, initiator_id)
    if not initiator:
        raise HTTPException(status_code=404, detail="Initiator not found")

    # Validate pets
    if len(battle.pet_ids) > 3 or len(battle.pet_ids) == 0:
        raise HTTPException(status_code=400, detail="Must have 1-3 pets in battle")

    # Check all pets belong to initiator and can battle
    for pet_id in battle.pet_ids:
        pet = await pet_repo.get_pet_by_id(db, pet_id)
        if not pet:
            raise HTTPException(status_code=404, detail=f"Pet {pet_id} not found")
        if pet.owner_id != initiator_id:
            raise HTTPException(status_code=403, detail=f"Pet {pet_id} not owned by initiator")
        if not pet.can_battle:
            raise HTTPException(
                status_code=400,
                detail=f"Pet {pet.name} cannot battle. Health, mood, or satiety too low!"
            )

    # If no defender specified, find a random opponent
    defender_id = battle.defender_id
    defender_pet_ids = []

    if not defender_id:
        # Find random user with pets
        # In a real implementation, this would use a matchmaking system
        # For now, we'll create a simple random opponent
        all_users = await db.execute("SELECT id FROM users WHERE id != :initiator_id LIMIT 10", {"initiator_id": initiator_id})
        potential_opponents = [row[0] for row in all_users]

        if potential_opponents:
            defender_id = random.choice(potential_opponents)
            defender_pets = await pet_repo.get_user_pets(db, defender_id)
            # Select random pets that can battle
            available_pets = [p for p in defender_pets if p.can_battle]
            if available_pets:
                num_pets = min(3, len(available_pets), len(battle.pet_ids))
                defender_pet_ids = [p.id for p in random.sample(available_pets, num_pets)]

    if not defender_id or not defender_pet_ids:
        raise HTTPException(status_code=404, detail="No suitable opponent found")

    # Create battle
    new_battle = await battle_repo.create_battle(
        db,
        initiator_id,
        battle.pet_ids,
        defender_id,
        defender_pet_ids
    )

    # Execute battle
    completed_battle = await battle_repo.execute_battle(db, new_battle.id)

    # Award rewards to winner
    winner = await user_repo.get_user_by_id(db, completed_battle.winner_id)
    await user_repo.add_coins(db, winner.id, completed_battle.coins_reward)
    await user_repo.add_experience(db, winner.id, completed_battle.experience_reward)

    # Update pet stats
    winner_is_initiator = completed_battle.winner_id == initiator_id
    for pet_id in battle.pet_ids:
        await pet_repo.update_pet_battle_stats(db, pet_id, winner_is_initiator)

    for pet_id in defender_pet_ids:
        await pet_repo.update_pet_battle_stats(db, pet_id, not winner_is_initiator)

    await db.commit()
    await db.refresh(completed_battle)

    return completed_battle


@router.get("/{battle_id}", response_model=BattleResponse)
async def get_battle(
    battle_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get battle by ID"""
    battle = await battle_repo.get_battle_by_id(db, battle_id)
    if not battle:
        raise HTTPException(status_code=404, detail="Battle not found")
    return battle


@router.get("/user/{user_id}", response_model=List[BattleResponse])
async def get_user_battles(
    user_id: int,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """Get user's recent battles"""
    battles = await battle_repo.get_user_battles(db, user_id, limit)
    return battles
