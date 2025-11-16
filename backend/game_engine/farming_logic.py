"""
Farming Logic - Handles farming missions and offline rewards
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
from sqlalchemy.orm import Session
from db.models.pet import Pet
from db.models.farming import FarmMission, ActiveFarming
from db.models.element import Element
from .economy_manager import EconomyManager
from .energy_manager import EnergyManager


class FarmingEngine:
    """Manages farming missions and offline reward calculation"""
    
    # Maximum offline farming time (in hours)
    MAX_OFFLINE_HOURS = 8
    
    @staticmethod
    def start_farming(
        db: Session,
        pet_id: int,
        mission_id: int
    ) -> Optional[ActiveFarming]:
        """
        Start a farming mission
        Returns: ActiveFarming instance or None if failed
        """
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        mission = db.query(FarmMission).filter(FarmMission.id == mission_id).first()
        
        if not pet or not mission:
            return None
        
        # Check requirements
        if pet.level < mission.required_level:
            return None
        
        if pet.stamina < mission.required_stamina:
            return None
        
        # Check and spend energy
        if not EnergyManager.spend_pet_energy(db, pet_id, mission.required_energy):
            return None
        
        # Check if pet already farming
        existing = db.query(ActiveFarming).filter(
            ActiveFarming.pet_id == pet_id,
            ActiveFarming.is_completed == False
        ).first()

        if existing:
            return None  # Already farming
        
        # Create active farming session
        now = datetime.utcnow()
        active_farming = ActiveFarming(
            user_id=pet.owner_id,
            pet_id=pet_id,
            mission_id=mission_id,
            started_at=now,
            ends_at=now + timedelta(minutes=mission.duration_minutes),
            estimated_coins=mission.base_coins_min,
            estimated_experience=mission.experience_reward,
            is_completed=False
        )
        
        db.add(active_farming)
        pet.last_farmed_at = datetime.utcnow()
        db.commit()
        db.refresh(active_farming)
        
        return active_farming
    
    @staticmethod
    def calculate_offline_rewards(
        db: Session,
        active_farming_id: int
    ) -> Dict:
        """
        Calculate farming rewards including offline time
        Caps at MAX_OFFLINE_HOURS
        """
        farming = db.query(ActiveFarming).filter(ActiveFarming.id == active_farming_id).first()
        if not farming or not farming.mission or not farming.pet:
            return {}
        
        mission = farming.mission
        pet = farming.pet
        
        # Calculate time elapsed
        now = datetime.utcnow()
        time_elapsed = (now - farming.started_at).total_seconds() / 60  # minutes
        
        # Cap at mission duration + MAX_OFFLINE_HOURS
        max_farming_time = mission.duration_minutes + (FarmingEngine.MAX_OFFLINE_HOURS * 60)
        actual_farming_time = min(time_elapsed, max_farming_time)
        
        # Base rewards (per mission completion)
        completions = int(actual_farming_time / mission.duration_minutes)
        
        # Calculate coin rewards
        base_coins = mission.min_reward + (
            (mission.max_reward - mission.min_reward) * (pet.stamina / 100)
        )
        total_coins = int(base_coins * completions)
        
        # Apply NFT bonuses
        if pet.is_nft and pet.nft:
            total_coins = int(total_coins * pet.nft.farm_speed_multiplier)
        
        # Apply element bonus if matches
        element_bonus = 1.0
        if pet.element_id and mission.bonus_element_id:
            if pet.element_id == mission.bonus_element_id:
                element_bonus = mission.bonus_multiplier
                total_coins = int(total_coins * element_bonus)
        
        # Calculate experience
        total_exp = mission.experience_reward * completions
        
        # Check for rare drops (NFT pets have higher chance)
        rare_drop_chance = 0.05  # 5% base chance
        if pet.is_nft and pet.nft:
            rare_drop_chance *= pet.nft.rare_drop_chance_boost
        
        got_rare_drop = (hash(str(farming.id) + str(now)) % 100) < (rare_drop_chance * 100)
        
        return {
            "completions": completions,
            "time_farmed_minutes": int(actual_farming_time),
            "time_capped": time_elapsed > max_farming_time,
            "coins_earned": total_coins,
            "experience_earned": total_exp,
            "element_bonus_applied": element_bonus > 1.0,
            "element_bonus_multiplier": element_bonus,
            "nft_bonus_applied": pet.is_nft,
            "rare_drop": got_rare_drop,
            "pet_id": pet.id,
            "mission_name": mission.name
        }
    
    @staticmethod
    def claim_farming_rewards(
        db: Session,
        active_farming_id: int
    ) -> Optional[Dict]:
        """
        Claim farming rewards and complete the session
        Returns: Reward details or None if failed
        """
        farming = db.query(ActiveFarming).filter(ActiveFarming.id == active_farming_id).first()
        if not farming or farming.is_claimed:
            return None

        pet = farming.pet
        if not pet:
            return None
        
        # Calculate rewards
        rewards = FarmingEngine.calculate_offline_rewards(db, active_farming_id)
        
        if not rewards:
            return None
        
        # Award coins
        EconomyManager.mint_coins(
            db,
            pet.owner_id,
            rewards["coins_earned"],
            f"Farming: {rewards['mission_name']}",
            reference_id=farming.id
        )
        
        # Award experience to pet
        pet.add_experience(rewards["experience_earned"])
        
        # Update pet farming stats
        pet.total_farm_earnings += rewards["coins_earned"]
        
        # Complete farming session
        farming.is_completed = True
        farming.is_claimed = True
        farming.claimed_at = datetime.utcnow()
        
        db.commit()
        
        return rewards
    
    @staticmethod
    def cancel_farming(
        db: Session,
        active_farming_id: int
    ) -> bool:
        """Cancel active farming session (no rewards)"""
        farming = db.query(ActiveFarming).filter(ActiveFarming.id == active_farming_id).first()
        if not farming or farming.is_completed:
            return False

        farming.is_completed = True
        farming.claimed_at = datetime.utcnow()
        db.commit()
        
        return True
    
    @staticmethod
    def get_active_farming_status(
        db: Session,
        pet_id: int
    ) -> Optional[Dict]:
        """Get current farming status for a pet"""
        farming = db.query(ActiveFarming).filter(
            ActiveFarming.pet_id == pet_id,
            ActiveFarming.is_completed == False
        ).first()
        
        if not farming or not farming.mission:
            return None
        
        now = datetime.utcnow()
        time_elapsed = (now - farming.started_at).total_seconds() / 60
        progress = min(100, int((time_elapsed / farming.mission.duration_minutes) * 100))
        
        # Calculate current projected rewards
        current_rewards = FarmingEngine.calculate_offline_rewards(db, farming.id)
        
        return {
            "id": farming.id,
            "mission_name": farming.mission.name,
            "started_at": farming.started_at.isoformat(),
            "estimated_completion": farming.estimated_completion.isoformat(),
            "progress_percent": progress,
            "is_complete": progress >= 100,
            "time_elapsed_minutes": int(time_elapsed),
            "current_rewards": current_rewards,
            "can_claim": progress >= 100
        }
    
    @staticmethod
    def get_available_missions(
        db: Session,
        pet_id: int
    ) -> list:
        """Get all farming missions available for a pet"""
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return []
        
        missions = db.query(FarmMission).filter(
            FarmMission.required_level <= pet.level
        ).all()
        
        result = []
        for mission in missions:
            # Check if pet meets requirements
            can_start = (
                pet.stamina >= mission.required_stamina and
                pet.energy >= mission.required_energy
            )
            
            # Calculate estimated rewards
            base_reward = mission.min_reward + (
                (mission.max_reward - mission.min_reward) * (pet.stamina / 100)
            )
            
            if pet.is_nft and pet.nft:
                base_reward *= pet.nft.farm_speed_multiplier
            
            element_bonus = False
            if pet.element_id and mission.bonus_element_id == pet.element_id:
                element_bonus = True
                base_reward *= mission.bonus_multiplier
            
            result.append({
                "id": mission.id,
                "name": mission.name,
                "description": mission.description,
                "duration_minutes": mission.duration_minutes,
                "required_level": mission.required_level,
                "required_stamina": mission.required_stamina,
                "required_energy": mission.required_energy,
                "estimated_coins": int(base_reward),
                "experience_reward": mission.experience_reward,
                "element_bonus": element_bonus,
                "can_start": can_start,
                "reason_cannot_start": None if can_start else "Insufficient stamina or energy"
            })
        
        return result
