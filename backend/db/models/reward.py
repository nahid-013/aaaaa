from sqlalchemy import Column, Integer, ForeignKey, Float, Date, Boolean
from sqlalchemy.orm import relationship
from db.base_class import Base
from datetime import date


class DailyReward(Base):
    __tablename__ = "daily_rewards"

    # User
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Pet (if reward is pet-specific)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=True)

    # Date
    reward_date = Column(Date, default=date.today, nullable=False)

    # Rewards collected
    coins_collected = Column(Integer, default=0, nullable=False)
    experience_collected = Column(Integer, default=0, nullable=False)
    ton_collected = Column(Float, default=0.0, nullable=False)

    # Tracking
    total_claims_today = Column(Integer, default=0, nullable=False)
    max_claims_per_day = Column(Integer, default=20, nullable=False)

    # Status
    is_claimed = Column(Boolean, default=False, nullable=False)

    # Relationships
    user = relationship("User", back_populates="daily_rewards")

    @property
    def can_claim_more(self) -> bool:
        """Check if user can claim more rewards today"""
        return self.total_claims_today < self.max_claims_per_day

    def __repr__(self):
        return f"<DailyReward User:{self.user_id} Date:{self.reward_date}>"
