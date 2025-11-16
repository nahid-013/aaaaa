from sqlalchemy import Column, Integer, ForeignKey, Enum, String, Boolean, JSON
from sqlalchemy.orm import relationship
from db.base_class import Base
import enum


class BattleStatus(str, enum.Enum):
    PENDING = "pending"
    ONGOING = "ongoing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Battle(Base):
    __tablename__ = "battles"

    # Participants
    initiator_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    defender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)

    # Battle info
    status = Column(Enum(BattleStatus), default=BattleStatus.PENDING, nullable=False)
    winner_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Rewards
    coins_reward = Column(Integer, default=0, nullable=False)
    experience_reward = Column(Integer, default=0, nullable=False)
    ton_reward = Column(Integer, default=0, nullable=False)

    # Battle log (JSON array of events)
    battle_log = Column(JSON, nullable=True)

    # Relationships
    initiator = relationship(
        "User",
        foreign_keys=[initiator_id],
        back_populates="battles_initiated"
    )
    defender = relationship(
        "User",
        foreign_keys=[defender_id],
        back_populates="battles_defended"
    )
    participants = relationship("BattleParticipant", back_populates="battle", cascade="all, delete-orphan")
    winner = relationship("User", foreign_keys=[winner_id])

    def __repr__(self):
        return f"<Battle {self.id} - {self.status.value}>"


class BattleParticipant(Base):
    __tablename__ = "battle_participants"

    battle_id = Column(Integer, ForeignKey("battles.id", ondelete="CASCADE"), nullable=False)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Position in team (1, 2, or 3)
    position = Column(Integer, nullable=False)

    # Battle performance
    damage_dealt = Column(Integer, default=0, nullable=False)
    damage_taken = Column(Integer, default=0, nullable=False)
    is_alive = Column(Boolean, default=True, nullable=False)

    # Relationships
    battle = relationship("Battle", back_populates="participants")
    pet = relationship("Pet", back_populates="battle_participations")

    def __repr__(self):
        return f"<BattleParticipant Battle:{self.battle_id} Pet:{self.pet_id}>"
