"""
Game Mechanics API - Energy, Seasons, Collections, Referrals
Comprehensive game systems endpoint
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from db.session import get_db
from game_engine import (
    EnergyManager,
    SeasonManager,
    ReferralManager,
    QuestManager,
    EconomyManager
)
from db.models.collection import Collection, UserCollection, BonusType
from db.models.user import User

router = APIRouter()

# === ENERGY ENDPOINTS ===

@router.get("/energy/user/{user_id}")
def get_user_energy_status(user_id: int, db: Session = Depends(get_db)):
    """Get user energy status with automatic restoration"""
    status = EnergyManager.get_user_energy_status(db, user_id)
    if not status:
        raise HTTPException(status_code=404, detail="User not found")
    return {"success": True, **status}

@router.get("/energy/pet/{pet_id}")
def get_pet_energy_status(pet_id: int, db: Session = Depends(get_db)):
    """Get pet energy status with automatic restoration"""
    status = EnergyManager.get_pet_energy_status(db, pet_id)
    if not status:
        raise HTTPException(status_code=404, detail="Pet not found")
    return {"success": True, **status}

# === SEASON ENDPOINTS ===

@router.get("/season/current")
def get_current_season(db: Session = Depends(get_db)):
    """Get current season information"""
    season_info = SeasonManager.get_season_info(db)
    return {"success": True, "season": season_info}

@router.get("/season/elements")
def get_all_elements_status(db: Session = Depends(get_db)):
    """Get all elements with season bonuses"""
    elements = SeasonManager.get_all_elements_status(db)
    return {"success": True, "elements": elements}

@router.post("/season/rotate")
def rotate_season(target_element_id: Optional[int] = None, db: Session = Depends(get_db)):
    """Manually rotate season (admin)"""
    new_season = SeasonManager.rotate_season(db, target_element_id)
    if not new_season:
        raise HTTPException(status_code=400, detail="Failed to rotate season")
    return {
        "success": True,
        "new_season": {
            "id": new_season.id,
            "name": new_season.name,
            "boost_multiplier": float(new_season.season_boost_multiplier)
        }
    }

# === REFERRAL ENDPOINTS ===

class ApplyReferralRequest(BaseModel):
    referral_code: str

@router.get("/referral/{user_id}/stats")
def get_referral_stats(user_id: int, db: Session = Depends(get_db)):
    """Get user referral statistics"""
    stats = ReferralManager.get_referral_stats(db, user_id)
    if not stats:
        raise HTTPException(status_code=404, detail="User not found")
    return {"success": True, **stats}

@router.post("/referral/{user_id}/apply")
def apply_referral_code(user_id: int, request: ApplyReferralRequest, db: Session = Depends(get_db)):
    """Apply referral code"""
    result = ReferralManager.apply_referral_code(db, user_id, request.referral_code)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result

@router.get("/referral/leaderboard")
def get_referral_leaderboard(limit: int = 10, db: Session = Depends(get_db)):
    """Get top referrers leaderboard"""
    leaderboard = ReferralManager.get_top_referrers(db, limit)
    return {"success": True, "leaderboard": leaderboard}

# === QUEST ENDPOINTS ===

@router.get("/quests/{user_id}/daily")
def get_daily_quests(user_id: int, db: Session = Depends(get_db)):
    """Get user's daily quests"""
    quests = QuestManager.get_daily_quests(db, user_id)
    return {"success": True, "quests": quests}

@router.post("/quests/{user_quest_id}/claim")
def claim_quest_reward(user_quest_id: int, db: Session = Depends(get_db)):
    """Claim quest reward"""
    reward = QuestManager.claim_quest_reward(db, user_quest_id)
    if not reward:
        raise HTTPException(status_code=400, detail="Quest not completed or already claimed")
    return {"success": True, **reward}

@router.get("/quests/{user_id}/summary")
def get_quest_summary(user_id: int, db: Session = Depends(get_db)):
    """Get quest summary"""
    summary = QuestManager.get_quest_summary(db, user_id)
    return {"success": True, **summary}

# === ECONOMY ENDPOINTS ===

@router.get("/economy/stats")
def get_economy_stats(db: Session = Depends(get_db)):
    """Get economy statistics (admin)"""
    stats = EconomyManager.get_economy_stats(db)
    return {"success": True, **stats}

@router.get("/economy/{user_id}/transactions")
def get_user_transactions(user_id: int, limit: int = 50, db: Session = Depends(get_db)):
    """Get user transaction history"""
    transactions = EconomyManager.get_user_transaction_history(db, user_id, limit)
    return {"success": True, "transactions": transactions}

# === COLLECTION ENDPOINTS ===

@router.get("/collections")
def get_all_collections(db: Session = Depends(get_db)):
    """Get all available collections"""
    collections = db.query(Collection).filter(Collection.is_active == True).all()
    
    result = []
    for col in collections:
        result.append({
            "id": col.id,
            "name": col.name,
            "description": col.description,
            "icon": col.icon,
            "required_count": col.required_count,
            "required_elements": col.required_elements,
            "difficulty": col.difficulty,
            "bonus_description": col.bonus_description,
            "is_seasonal": col.is_seasonal
        })
    
    return {"success": True, "collections": result}

@router.get("/collections/{user_id}/progress")
def get_user_collection_progress(user_id: int, db: Session = Depends(get_db)):
    """Get user's collection progress"""
    user_collections = db.query(UserCollection).filter(
        UserCollection.user_id == user_id
    ).all()
    
    result = []
    for uc in user_collections:
        result.append({
            "id": uc.id,
            "collection_name": uc.collection.name,
            "progress": uc.progress,
            "required": uc.collection.required_count,
            "progress_percent": uc.progress_percentage,
            "is_completed": uc.is_completed,
            "bonus_active": uc.bonus_active,
            "bonus_description": uc.collection.bonus_description
        })
    
    return {"success": True, "collections": result}

@router.post("/collections/{user_id}/{collection_id}/claim")
def claim_collection_bonus(user_id: int, collection_id: int, db: Session = Depends(get_db)):
    """Claim collection completion bonus"""
    user_collection = db.query(UserCollection).filter(
        UserCollection.user_id == user_id,
        UserCollection.collection_id == collection_id
    ).first()
    
    if not user_collection:
        raise HTTPException(status_code=404, detail="Collection progress not found")
    
    if user_collection.claim_bonus():
        db.commit()
        return {
            "success": True,
            "message": "Bonus claimed successfully",
            "bonus": user_collection.collection.bonus_description
        }
    else:
        raise HTTPException(status_code=400, detail="Collection not completed or already claimed")

# === INITIALIZATION ENDPOINT ===

@router.post("/init/daily-quests")
def initialize_daily_quests(db: Session = Depends(get_db)):
    """Initialize daily quest templates (run once)"""
    count = QuestManager.create_daily_quests_template(db)
    return {"success": True, "quests_created": count}
