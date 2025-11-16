from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey, TIMESTAMP, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class Achievement(Base):
    """Модель достижений"""
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)

    # Условия
    achievement_type = Column(String(50), index=True)  # total_battles, breed_count, collect_species и т.д.
    goal_amount = Column(Integer)  # Необходимое количество для выполнения

    # Награды
    reward_coins = Column(BigInteger, default=0)
    reward_premium = Column(Integer, default=0)
    points = Column(Integer, default=10)  # Очки достижения

    # Метаданные
    icon_url = Column(String(255))
    rarity = Column(String(20), default="common")  # common, rare, epic, legendary

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    user_achievements = relationship("UserAchievement", back_populates="achievement", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Achievement {self.name} ({self.rarity})>"

    @property
    def reward_summary(self) -> str:
        """Возвращает краткое описание наград"""
        rewards = []
        if self.reward_coins > 0:
            rewards.append(f"{self.reward_coins} coins")
        if self.reward_premium > 0:
            rewards.append(f"{self.reward_premium} premium")
        if self.points > 0:
            rewards.append(f"{self.points} points")
        return ", ".join(rewards) if rewards else "No rewards"


class UserAchievement(Base):
    """Модель достижений пользователя"""
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    achievement_id = Column(Integer, ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False, index=True)

    # Прогресс
    progress = Column(Integer, default=0)  # Текущий прогресс
    is_unlocked = Column(Boolean, default=False, index=True)
    is_claimed = Column(Boolean, default=False)  # Награда получена

    unlocked_at = Column(TIMESTAMP, nullable=True)
    claimed_at = Column(TIMESTAMP, nullable=True)

    # Relationships
    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")

    def __repr__(self):
        return f"<UserAchievement User:{self.user_id} Achievement:{self.achievement_id}>"

    @property
    def progress_percentage(self) -> float:
        """Возвращает процент выполнения достижения"""
        if not self.achievement or not self.achievement.goal_amount:
            return 0.0
        return min(100.0, (self.progress / self.achievement.goal_amount) * 100)

    @property
    def is_complete(self) -> bool:
        """Проверка, выполнено ли достижение"""
        if not self.achievement:
            return False
        return self.progress >= self.achievement.goal_amount

    def update_progress(self, amount: int = 1):
        """
        Обновляет прогресс достижения

        Args:
            amount: Количество для добавления к прогрессу
        """
        self.progress += amount

        # Автоматически разблокировать, если выполнено
        if self.is_complete and not self.is_unlocked:
            self.unlock()

    def unlock(self):
        """Разблокирует достижение"""
        self.is_unlocked = True
        self.unlocked_at = func.now()

    def claim(self) -> dict:
        """
        Забирает награду за достижение

        Returns:
            Словарь с наградами или None
        """
        if not self.is_unlocked or self.is_claimed:
            return None

        self.is_claimed = True
        self.claimed_at = func.now()

        return {
            "coins": self.achievement.reward_coins,
            "premium": self.achievement.reward_premium,
            "points": self.achievement.points
        }
