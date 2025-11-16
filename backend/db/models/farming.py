from sqlalchemy import Column, Integer, String, BigInteger, Boolean, DECIMAL, ForeignKey, TIMESTAMP, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base
from datetime import datetime, timedelta
from enum import Enum


class FarmingStatus(str, Enum):
    """Farming session status"""
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CLAIMED = "claimed"
    CANCELLED = "cancelled"


class FarmMission(Base):
    """Модель фарм-миссий"""
    __tablename__ = "farm_missions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)

    # Требования
    required_level = Column(Integer, default=1)
    required_stamina = Column(Integer, default=10)  # Минимальная выносливость питомца
    energy_cost = Column(Integer, default=20)
    duration_minutes = Column(Integer, default=60)  # Длительность миссии

    # Базовые награды
    base_coins_min = Column(BigInteger)
    base_coins_max = Column(BigInteger)
    experience_reward = Column(Integer)

    # Бонусы
    element_bonus_multiplier = Column(DECIMAL(3, 2), default=1.0)  # Бонус за стихию

    # Метаданные
    icon_url = Column(String(255))
    is_active = Column(Boolean, default=True, index=True)

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    active_sessions = relationship("ActiveFarming", back_populates="mission")

    def __repr__(self):
        return f"<FarmMission {self.name} ({self.duration_minutes}m)>"

    def calculate_reward(self, pet_stamina: int, nft_multiplier: float = 1.0) -> dict:
        """
        Рассчитывает награду за фарм миссию

        Args:
            pet_stamina: Выносливость питомца
            nft_multiplier: Множитель от NFT (если питомец NFT)

        Returns:
            Словарь с наградами {coins, experience}
        """
        import random

        # Базовая награда монетами (случайная в пределах min-max)
        base_coins = random.randint(self.base_coins_min, self.base_coins_max)

        # Бонус от выносливости (каждые 10 выносливости = +10% награды)
        stamina_bonus = 1.0 + (pet_stamina / 100)

        # Итоговые награды
        total_coins = int(base_coins * stamina_bonus * nft_multiplier)
        total_exp = int(self.experience_reward * stamina_bonus)

        return {
            "coins": total_coins,
            "experience": total_exp
        }


class ActiveFarming(Base):
    """Модель активных фарм-сессий"""
    __tablename__ = "active_farming"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    mission_id = Column(Integer, ForeignKey("farm_missions.id"), nullable=False)

    # Прогресс
    started_at = Column(TIMESTAMP, server_default=func.now())
    ends_at = Column(TIMESTAMP, nullable=False)
    is_completed = Column(Boolean, default=False, index=True)
    is_claimed = Column(Boolean, default=False)

    # Награды (рассчитываются при старте)
    estimated_coins = Column(BigInteger)
    estimated_experience = Column(Integer)

    claimed_at = Column(TIMESTAMP, nullable=True)

    # Relationships
    user = relationship("User", backref="active_farms")
    pet = relationship("Pet", back_populates="active_farming")
    mission = relationship("FarmMission", back_populates="active_sessions")

    def __repr__(self):
        return f"<ActiveFarming User:{self.user_id} Pet:{self.pet_id} Mission:{self.mission_id}>"

    @property
    def is_ready(self) -> bool:
        """Проверка, завершена ли миссия"""
        if self.is_completed:
            return True
        return datetime.utcnow() >= self.ends_at

    @property
    def time_remaining(self) -> timedelta:
        """Возвращает оставшееся время"""
        if self.is_ready:
            return timedelta(0)
        return self.ends_at - datetime.utcnow()

    @property
    def progress_percentage(self) -> float:
        """Возвращает процент выполнения"""
        if self.is_ready:
            return 100.0

        total_duration = (self.ends_at - self.started_at).total_seconds()
        elapsed = (datetime.utcnow() - self.started_at).total_seconds()

        return min(100.0, (elapsed / total_duration) * 100)

    def claim_rewards(self) -> dict:
        """
        Забирает награды

        Returns:
            Словарь с наградами или None если нельзя забрать
        """
        if not self.is_ready or self.is_claimed:
            return None

        self.is_completed = True
        self.is_claimed = True
        self.claimed_at = func.now()

        return {
            "coins": self.estimated_coins,
            "experience": self.estimated_experience
        }
