from sqlalchemy import Column, Integer, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from db.base_class import Base
from datetime import datetime, timedelta
import enum


class BreedingStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class Breeding(Base):
    __tablename__ = "breedings"

    # Owner
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Parents
    parent1_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    parent2_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)

    # Offspring
    offspring_id = Column(Integer, ForeignKey("pets.id", ondelete="SET NULL"), nullable=True)

    # Status
    status = Column(Enum(BreedingStatus), default=BreedingStatus.PENDING, nullable=False)

    # Timing
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    # Cost
    coins_cost = Column(Integer, default=500, nullable=False)

    # Relationships
    owner = relationship("User", back_populates="breedings")
    parent1 = relationship(
        "Pet",
        foreign_keys=[parent1_id],
        back_populates="parent1_breedings"
    )
    parent2 = relationship(
        "Pet",
        foreign_keys=[parent2_id],
        back_populates="parent2_breedings"
    )
    offspring = relationship(
        "Pet",
        foreign_keys=[offspring_id],
        back_populates="offspring_breedings"
    )

    @property
    def is_ready(self) -> bool:
        """Check if breeding is complete"""
        if self.status != BreedingStatus.IN_PROGRESS:
            return False

        # Breeding takes 24 hours
        completion_time = self.started_at + timedelta(hours=24)
        return datetime.utcnow() >= completion_time

    def __repr__(self):
        return f"<Breeding {self.id} - {self.status.value}>"
