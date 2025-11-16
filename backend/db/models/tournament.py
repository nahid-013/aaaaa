from sqlalchemy import Column, Integer, String, BigInteger, Boolean, DECIMAL, ForeignKey, TIMESTAMP, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base
from datetime import datetime


class Tournament(Base):
    """Модель турниров"""
    __tablename__ = "tournaments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)

    # Правила
    entry_fee_coins = Column(BigInteger, default=0)
    entry_fee_premium = Column(Integer, default=0)
    entry_fee_ton = Column(DECIMAL(10, 4), default=0)

    min_level = Column(Integer, default=1)  # Минимальный уровень для участия
    max_participants = Column(Integer, default=32)  # Максимум участников
    nft_only = Column(Boolean, default=False)  # Только для NFT владельцев

    # Призы
    prize_pool_coins = Column(BigInteger, default=0)
    prize_pool_ton = Column(DECIMAL(10, 4), default=0)
    prize_distribution = Column(JSONB)  # {"1": "50%", "2": "30%", "3": "20%"}

    # Статус
    status = Column(String(20), default="upcoming", index=True)  # upcoming, registration, active, completed

    # Временные рамки
    registration_start = Column(TIMESTAMP)
    registration_end = Column(TIMESTAMP)
    tournament_start = Column(TIMESTAMP)
    tournament_end = Column(TIMESTAMP)

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    participants = relationship("TournamentParticipant", back_populates="tournament", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Tournament {self.name} - {self.status}>"

    @property
    def is_registration_open(self) -> bool:
        """Проверка, открыта ли регистрация"""
        now = datetime.utcnow()
        return (
            self.status in ["upcoming", "registration"]
            and self.registration_start <= now <= self.registration_end
        )

    @property
    def is_active(self) -> bool:
        """Проверка, активен ли турнир"""
        return self.status == "active"

    @property
    def is_completed(self) -> bool:
        """Проверка, завершен ли турнир"""
        return self.status == "completed"

    @property
    def participant_count(self) -> int:
        """Количество участников"""
        return len(self.participants) if self.participants else 0

    @property
    def is_full(self) -> bool:
        """Проверка, заполнен ли турнир"""
        return self.participant_count >= self.max_participants

    def calculate_prize(self, placement: int) -> dict:
        """
        Рассчитывает приз для позиции

        Args:
            placement: Место в турнире (1, 2, 3...)

        Returns:
            Словарь с призами {coins, ton}
        """
        if not self.prize_distribution or str(placement) not in self.prize_distribution:
            return {"coins": 0, "ton": 0}

        percentage_str = self.prize_distribution[str(placement)]
        percentage = float(percentage_str.replace("%", "")) / 100

        return {
            "coins": int(self.prize_pool_coins * percentage),
            "ton": float(self.prize_pool_ton * percentage)
        }


class TournamentParticipant(Base):
    """Модель участника турнира"""
    __tablename__ = "tournament_participants"

    id = Column(Integer, primary_key=True, index=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)

    # Результаты
    placement = Column(Integer, nullable=True)  # Место в турнире
    total_wins = Column(Integer, default=0)
    total_losses = Column(Integer, default=0)
    prize_won_coins = Column(BigInteger, default=0)
    prize_won_ton = Column(DECIMAL(10, 4), default=0)

    joined_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    tournament = relationship("Tournament", back_populates="participants")
    user = relationship("User", backref="tournament_participations")
    pet = relationship("Pet", backref="tournament_entries")

    def __repr__(self):
        return f"<TournamentParticipant User:{self.user_id} Tournament:{self.tournament_id}>"

    @property
    def win_rate(self) -> float:
        """Процент побед"""
        total = self.total_wins + self.total_losses
        if total == 0:
            return 0.0
        return (self.total_wins / total) * 100

    def record_win(self):
        """Записывает победу"""
        self.total_wins += 1

    def record_loss(self):
        """Записывает поражение"""
        self.total_losses += 1

    def award_prize(self, coins: int, ton: float):
        """
        Выдает приз участнику

        Args:
            coins: Количество монет
            ton: Количество TON
        """
        self.prize_won_coins = coins
        self.prize_won_ton = ton
