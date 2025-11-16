from sqlalchemy import Column, String, Integer, Float, ForeignKey, Enum, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from db.base_class import Base
import enum
from datetime import datetime


class QuestDifficulty(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


class QuestStatus(str, enum.Enum):
    AVAILABLE = "available"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class Quest(Base):
    """Базовый шаблон квеста"""
    __tablename__ = "quests"

    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(Enum(QuestDifficulty), nullable=False)

    # Требования
    required_level = Column(Integer, default=1, nullable=False)
    required_power = Column(Integer, default=0, nullable=False)

    # Награды
    coins_reward = Column(Integer, default=0, nullable=False)
    experience_reward = Column(Integer, default=0, nullable=False)
    case_reward_id = Column(Integer, ForeignKey("cases.id"), nullable=True)

    # Время прохождения (в минутах)
    duration_minutes = Column(Integer, default=30, nullable=False)

    # Активность
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    case_reward = relationship("Case", foreign_keys=[case_reward_id])
    user_quests = relationship("UserQuest", back_populates="quest")

    def __repr__(self):
        return f"<Quest {self.title} - {self.difficulty.value}>"


class UserQuest(Base):
    """Связь пользователя с квестом"""
    __tablename__ = "user_quests"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    quest_id = Column(Integer, ForeignKey("quests.id", ondelete="CASCADE"), nullable=False)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)

    status = Column(Enum(QuestStatus), default=QuestStatus.AVAILABLE, nullable=False)

    # Время
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Прогресс
    progress = Column(Integer, default=0, nullable=False)  # 0-100%

    # Relationships
    user = relationship("User")
    quest = relationship("Quest", back_populates="user_quests")
    pet = relationship("Pet")

    def __repr__(self):
        return f"<UserQuest user:{self.user_id} quest:{self.quest_id} - {self.status.value}>"
