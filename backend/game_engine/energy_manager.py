"""
Energy Manager - Handles energy restoration and consumption
"""
from datetime import datetime, timedelta
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from db.models.user import User
from db.models.pet import Pet


class EnergyManager:
    """Manages energy restoration and consumption for users and pets"""
    
    # Energy restoration rates (per minute)
    USER_ENERGY_RATE = 1  # 1 energy per minute
    PET_ENERGY_RATE = 2   # 2 energy per minute
    
    @staticmethod
    def restore_user_energy(db: Session, user_id: int) -> Tuple[int, int]:
        """
        Restore user energy based on time elapsed
        Returns: (current_energy, energy_restored)
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return 0, 0
        
        # Calculate time elapsed since last update
        now = datetime.utcnow()
        time_elapsed = (now - user.last_energy_update).total_seconds() / 60  # minutes
        
        # Calculate energy to restore
        energy_to_restore = int(time_elapsed * EnergyManager.USER_ENERGY_RATE)
        
        # Apply NFT bonus if user has premium
        if user.is_premium:
            energy_to_restore = int(energy_to_restore * 1.2)  # 20% faster
        
        # Restore energy (cap at max_energy)
        old_energy = user.energy
        user.energy = min(user.max_energy, user.energy + energy_to_restore)
        user.last_energy_update = now
        
        db.commit()
        db.refresh(user)
        
        return user.energy, user.energy - old_energy
    
    @staticmethod
    def restore_pet_energy(db: Session, pet_id: int) -> Tuple[int, int]:
        """
        Restore pet energy based on time elapsed
        Returns: (current_energy, energy_restored)
        """
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return 0, 0
        
        # Calculate time elapsed
        now = datetime.utcnow()
        last_update = pet.last_played or pet.created_at
        time_elapsed = (now - last_update).total_seconds() / 60  # minutes
        
        # Calculate energy to restore
        energy_to_restore = int(time_elapsed * EnergyManager.PET_ENERGY_RATE)
        
        # Apply NFT bonus
        if pet.is_nft and pet.nft:
            nft_bonus = pet.nft.max_energy_boost
            max_energy = pet.max_energy + nft_bonus
        else:
            max_energy = pet.max_energy
        
        # Restore energy
        old_energy = pet.energy
        pet.energy = min(max_energy, pet.energy + energy_to_restore)
        pet.last_played = now
        
        db.commit()
        db.refresh(pet)
        
        return pet.energy, pet.energy - old_energy
    
    @staticmethod
    def spend_user_energy(db: Session, user_id: int, amount: int) -> bool:
        """
        Spend user energy
        Returns: True if successful, False if insufficient energy
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        # First restore energy
        EnergyManager.restore_user_energy(db, user_id)
        db.refresh(user)
        
        if user.energy < amount:
            return False
        
        user.energy -= amount
        user.last_energy_update = datetime.utcnow()
        db.commit()
        
        return True
    
    @staticmethod
    def spend_pet_energy(db: Session, pet_id: int, amount: int) -> bool:
        """
        Spend pet energy
        Returns: True if successful, False if insufficient energy
        """
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return False
        
        # First restore energy
        EnergyManager.restore_pet_energy(db, pet_id)
        db.refresh(pet)
        
        if pet.energy < amount:
            return False
        
        pet.energy -= amount
        pet.last_played = datetime.utcnow()
        db.commit()
        
        return True
    
    @staticmethod
    def get_time_to_full_user(db: Session, user_id: int) -> Optional[timedelta]:
        """Get time until user energy is full"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # Restore first to get current value
        EnergyManager.restore_user_energy(db, user_id)
        db.refresh(user)
        
        if user.energy >= user.max_energy:
            return timedelta(0)
        
        energy_needed = user.max_energy - user.energy
        rate = EnergyManager.USER_ENERGY_RATE
        
        if user.is_premium:
            rate *= 1.2
        
        minutes_needed = energy_needed / rate
        return timedelta(minutes=minutes_needed)
    
    @staticmethod
    def get_time_to_full_pet(db: Session, pet_id: int) -> Optional[timedelta]:
        """Get time until pet energy is full"""
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return None
        
        # Restore first
        EnergyManager.restore_pet_energy(db, pet_id)
        db.refresh(pet)
        
        max_energy = pet.max_energy
        if pet.is_nft and pet.nft:
            max_energy += pet.nft.max_energy_boost
        
        if pet.energy >= max_energy:
            return timedelta(0)
        
        energy_needed = max_energy - pet.energy
        minutes_needed = energy_needed / EnergyManager.PET_ENERGY_RATE
        
        return timedelta(minutes=minutes_needed)
    
    @staticmethod
    def get_user_energy_status(db: Session, user_id: int) -> dict:
        """Get complete energy status for user"""
        EnergyManager.restore_user_energy(db, user_id)
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {}
        
        time_to_full = EnergyManager.get_time_to_full_user(db, user_id)
        
        return {
            "current_energy": user.energy,
            "max_energy": user.max_energy,
            "percentage": int((user.energy / user.max_energy) * 100),
            "is_full": user.energy >= user.max_energy,
            "time_to_full_minutes": int(time_to_full.total_seconds() / 60) if time_to_full else 0,
            "restoration_rate": EnergyManager.USER_ENERGY_RATE * (1.2 if user.is_premium else 1.0),
            "last_update": user.last_energy_update.isoformat()
        }
    
    @staticmethod
    def get_pet_energy_status(db: Session, pet_id: int) -> dict:
        """Get complete energy status for pet"""
        EnergyManager.restore_pet_energy(db, pet_id)
        
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return {}
        
        max_energy = pet.max_energy
        if pet.is_nft and pet.nft:
            max_energy += pet.nft.max_energy_boost
        
        time_to_full = EnergyManager.get_time_to_full_pet(db, pet_id)
        
        return {
            "current_energy": pet.energy,
            "max_energy": max_energy,
            "base_max_energy": pet.max_energy,
            "nft_bonus": pet.nft.max_energy_boost if (pet.is_nft and pet.nft) else 0,
            "percentage": int((pet.energy / max_energy) * 100),
            "is_full": pet.energy >= max_energy,
            "time_to_full_minutes": int(time_to_full.total_seconds() / 60) if time_to_full else 0,
            "restoration_rate": EnergyManager.PET_ENERGY_RATE,
            "last_update": (pet.last_played or pet.created_at).isoformat()
        }
