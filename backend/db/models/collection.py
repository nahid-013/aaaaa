"""
Collection Models - Pet collections with bonuses
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DECIMAL, ForeignKey, DateTime, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db.base_class import Base
from datetime import datetime
from enum import Enum


class BonusType(str, Enum):
    """Types of collection bonuses"""
    ENERGY_MAX = "energy_max"  # Increase max energy
    COINS_BOOST = "coins_boost"  # Increase coin earnings
    EXP_BOOST = "exp_boost"  # Increase experience gain
    STATS_BOOST = "stats_boost"  # Increase pet stats
    RARE_DROP = "rare_drop"  # Increase rare drop chance
    BREEDING_DISCOUNT = "breeding_discount"  # Discount on breeding
    FARMING_BOOST = "farming_boost"  # Boost farming rewards


class Collection(Base):
    """Pet collections that give bonuses when completed"""
    __tablename__ = "collections"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    icon = Column(String(255))
    
    # Requirements
    required_elements = Column(JSON)  # List of element IDs required
    required_species = Column(JSON)  # List of species IDs required (optional)
    required_count = Column(Integer, default=1)  # How many pets needed
    
    # Bonuses
    bonus_type = Column(SQLEnum(BonusType), nullable=False)
    bonus_value = Column(Integer, nullable=False)  # Numeric value of bonus
    bonus_multiplier = Column(DECIMAL(10, 2), default=1.0)  # Multiplier bonuses
    
    # Display
    difficulty = Column(String(20), default="medium")  # easy, medium, hard, legendary
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    is_seasonal = Column(Boolean, default=False)
    season_ends_at = Column(DateTime, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user_collections = relationship("UserCollection", back_populates="collection", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Collection {self.name}>"
    
    @property
    def bonus_description(self) -> str:
        """Get human-readable bonus description"""
        if self.bonus_type == BonusType.ENERGY_MAX:
            return f"+{self.bonus_value} Max Energy"
        elif self.bonus_type == BonusType.COINS_BOOST:
            return f"+{self.bonus_value}% Coin Earnings"
        elif self.bonus_type == BonusType.EXP_BOOST:
            return f"+{self.bonus_value}% Experience"
        elif self.bonus_type == BonusType.STATS_BOOST:
            return f"+{self.bonus_value} to All Stats"
        elif self.bonus_type == BonusType.RARE_DROP:
            return f"+{self.bonus_value}% Rare Drop Chance"
        elif self.bonus_type == BonusType.BREEDING_DISCOUNT:
            return f"{self.bonus_value}% Breeding Discount"
        elif self.bonus_type == BonusType.FARMING_BOOST:
            return f"+{self.bonus_value}% Farming Rewards"
        return "Unknown Bonus"


class UserCollection(Base):
    """User progress on collections"""
    __tablename__ = "user_collections"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    collection_id = Column(Integer, ForeignKey("collections.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Progress
    progress = Column(Integer, default=0)  # Current count
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Bonus status
    bonus_active = Column(Boolean, default=False)
    bonus_claimed = Column(Boolean, default=False)
    bonus_claimed_at = Column(DateTime, nullable=True)
    
    # Contributing pets (JSON list of pet IDs)
    contributing_pet_ids = Column(JSON, default=list)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="collections")
    collection = relationship("Collection", back_populates="user_collections")
    
    def __repr__(self):
        return f"<UserCollection user={self.user_id} collection={self.collection_id} progress={self.progress}>"
    
    @property
    def progress_percentage(self) -> int:
        """Calculate completion percentage"""
        if not self.collection:
            return 0
        return min(100, int((self.progress / self.collection.required_count) * 100))
    
    def add_progress(self, amount: int = 1, pet_id: int = None):
        """Increment progress"""
        self.progress += amount
        
        # Add pet to contributing list
        if pet_id and pet_id not in self.contributing_pet_ids:
            if not self.contributing_pet_ids:
                self.contributing_pet_ids = []
            self.contributing_pet_ids.append(pet_id)
        
        # Check if completed
        if self.progress >= self.collection.required_count and not self.is_completed:
            self.is_completed = True
            self.completed_at = datetime.utcnow()
    
    def claim_bonus(self):
        """Claim collection bonus"""
        if self.is_completed and not self.bonus_claimed:
            self.bonus_active = True
            self.bonus_claimed = True
            self.bonus_claimed_at = datetime.utcnow()
            return True
        return False
