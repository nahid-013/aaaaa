from sqlalchemy import Column, String, Integer, ForeignKey, Enum, Boolean, DateTime, JSON
from sqlalchemy.orm import relationship
from db.base_class import Base
import enum
from datetime import datetime, timedelta


class CaseRarity(str, enum.Enum):
    COMMON = "common"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"
    MYTHIC = "mythic"


class CaseElement(str, enum.Enum):
    FIRE = "Fire"
    WATER = "Water"
    AIR = "Air"
    EARTH = "Earth"
    ETHER = "Ether"
    RANDOM = "Random"  # Can drop any element


class Case(Base):
    """Case with pets - loot box system"""
    __tablename__ = "cases"

    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    rarity = Column(Enum(CaseRarity), nullable=False, default=CaseRarity.COMMON)
    element = Column(Enum(CaseElement), nullable=False, default=CaseElement.RANDOM)

    # Drop chances for pet rarities (in percent)
    # Example: {"common": 60, "rare": 25, "epic": 10, "legendary": 4, "mythic": 1}
    drop_rates = Column(JSON, nullable=False)

    # Opening time in seconds (based on rarity)
    opening_time_seconds = Column(Integer, default=0, nullable=False)

    # Price (if sold in shop)
    price_coins = Column(Integer, default=0, nullable=False)
    price_premium = Column(Integer, default=0, nullable=False)

    # Activity status
    is_active = Column(Boolean, default=True, nullable=False)

    # Image/icon
    icon_url = Column(String, nullable=True)

    # Relationships
    user_cases = relationship("UserCase", back_populates="case")

    def __repr__(self):
        return f"<Case {self.name} - {self.rarity.value} - {self.element.value}>"

    @staticmethod
    def get_opening_time_by_rarity(rarity: CaseRarity) -> int:
        """Get opening time in seconds based on rarity"""
        opening_times = {
            CaseRarity.COMMON: 60,  # 1 minute
            CaseRarity.RARE: 300,  # 5 minutes
            CaseRarity.EPIC: 1800,  # 30 minutes
            CaseRarity.LEGENDARY: 3600,  # 1 hour
            CaseRarity.MYTHIC: 21600,  # 6 hours
        }
        return opening_times.get(rarity, 60)

    @staticmethod
    def get_default_drop_rates(rarity: CaseRarity) -> dict:
        """Get default drop rates based on case rarity"""
        drop_rates = {
            CaseRarity.COMMON: {"common": 70, "rare": 25, "epic": 4, "legendary": 1, "mythic": 0},
            CaseRarity.RARE: {"common": 50, "rare": 35, "epic": 12, "legendary": 2, "mythic": 1},
            CaseRarity.EPIC: {"common": 30, "rare": 40, "epic": 22, "legendary": 7, "mythic": 1},
            CaseRarity.LEGENDARY: {"common": 10, "rare": 30, "epic": 35, "legendary": 20, "mythic": 5},
            CaseRarity.MYTHIC: {"common": 0, "rare": 10, "epic": 30, "legendary": 40, "mythic": 20},
        }
        return drop_rates.get(rarity, drop_rates[CaseRarity.COMMON])


class UserCase(Base):
    """User's cases - tracks case ownership and opening status"""
    __tablename__ = "user_cases"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    case_id = Column(Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False)

    # Unlocking status
    is_unlocking = Column(Boolean, default=False, nullable=False)
    unlock_started_at = Column(DateTime, nullable=True)
    can_open_at = Column(DateTime, nullable=True)  # When the case becomes available to open

    # Opening status
    is_opened = Column(Boolean, default=False, nullable=False)
    opened_at = Column(DateTime, nullable=True)

    # Rewards received (after opening)
    received_pet_id = Column(Integer, ForeignKey("pets.id"), nullable=True)
    received_coins = Column(Integer, default=0, nullable=False)
    received_experience = Column(Integer, default=0, nullable=False)

    # Relationships
    user = relationship("User")
    case = relationship("Case", back_populates="user_cases")
    received_pet = relationship("Pet", foreign_keys=[received_pet_id])

    def __repr__(self):
        return f"<UserCase user:{self.user_id} case:{self.case_id} unlocking:{self.is_unlocking} opened:{self.is_opened}>"

    @property
    def is_ready_to_open(self) -> bool:
        """Check if case is ready to be opened"""
        if self.is_opened:
            return False
        if not self.is_unlocking:
            return False
        if not self.can_open_at:
            return True
        return datetime.utcnow() >= self.can_open_at

    @property
    def time_remaining_seconds(self) -> int:
        """Get remaining time in seconds until case can be opened"""
        if not self.is_unlocking or not self.can_open_at:
            return 0
        if self.is_opened:
            return 0
        remaining = (self.can_open_at - datetime.utcnow()).total_seconds()
        return max(0, int(remaining))

    def start_unlocking(self, opening_time_seconds: int):
        """Start the unlocking process"""
        self.is_unlocking = True
        self.unlock_started_at = datetime.utcnow()
        self.can_open_at = datetime.utcnow() + timedelta(seconds=opening_time_seconds)

    def instant_unlock(self):
        """Instantly unlock the case (for admin or premium features)"""
        self.is_unlocking = True
        self.unlock_started_at = datetime.utcnow()
        self.can_open_at = datetime.utcnow()
