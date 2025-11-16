from sqlalchemy import Column, Integer, Float, ForeignKey, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class SoloRun(Base):
    """Model for solo run sessions"""
    __tablename__ = "solo_runs"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Run metrics
    distance = Column(Float, default=0.0, nullable=False)
    obstacles_cleared = Column(Integer, default=0, nullable=False)
    duration = Column(Float, default=0.0, nullable=False)
    perfect_run = Column(Boolean, default=False, nullable=False)

    # Rewards earned
    coins_earned = Column(Integer, default=0, nullable=False)
    ton_earned = Column(Float, default=0.0, nullable=False)
    experience_earned = Column(Integer, default=0, nullable=False)
    case_earned = Column(Integer, nullable=True)  # ID of case if earned

    # Timestamps
    started_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    completed_at = Column(TIMESTAMP, nullable=True)

    # Relationships
    pet = relationship("Pet", backref="solo_runs")
    user = relationship("User", backref="solo_runs")

    def __repr__(self):
        return f"<SoloRun {self.id} - Pet {self.pet_id} - Distance {self.distance}m>"
