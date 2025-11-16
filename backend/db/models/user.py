from sqlalchemy import Column, String, Integer, BigInteger, Boolean, Float, TIMESTAMP, Date, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class User(Base):
    __tablename__ = "users"

    telegram_id = Column(BigInteger, unique=True, nullable=False, index=True)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)

    # Game statistics
    coins = Column(BigInteger, default=1000, nullable=False)  # Игровая валюта
    premium_currency = Column(Integer, default=0, nullable=False)  # Премиум валюта
    experience = Column(BigInteger, default=0, nullable=False)
    level = Column(Integer, default=1, nullable=False)

    # Energy system
    energy = Column(Integer, default=100, nullable=False)
    max_energy = Column(Integer, default=100, nullable=False)
    last_energy_update = Column(TIMESTAMP, server_default=func.now())

    # TON integration
    ton_wallet_address = Column(String, nullable=True)
    ton_balance = Column(Float, default=0.0, nullable=False)

    # Premium status
    is_premium = Column(Boolean, default=False)

    # Admin status
    is_admin = Column(Boolean, default=False, nullable=False)

    # Referral system
    referral_code = Column(String(20), unique=True, nullable=True)
    referred_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    referral_count = Column(Integer, default=0)
    referral_rewards = Column(Integer, default=0)

    # PvP stats
    total_battles = Column(Integer, default=0, nullable=False)
    total_wins = Column(Integer, default=0, nullable=False)
    rating = Column(Integer, default=1000, nullable=False)  # PvP rating

    # Daily rewards
    last_daily_reward = Column(Date, nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    pets = relationship("Pet", back_populates="owner", cascade="all, delete-orphan")

    battles_initiated = relationship(
        "Battle",
        foreign_keys="Battle.initiator_id",
        back_populates="initiator",
        cascade="all, delete-orphan"
    )
    battles_defended = relationship(
        "Battle",
        foreign_keys="Battle.defender_id",
        back_populates="defender"
    )

    breedings = relationship("Breeding", back_populates="owner", cascade="all, delete-orphan")
    daily_rewards = relationship("DailyReward", back_populates="user", cascade="all, delete-orphan")

    # New relationships for Elementa
    nfts = relationship("NFT", back_populates="user", cascade="all, delete-orphan")
    inventory = relationship("UserInventory", back_populates="user", cascade="all, delete-orphan")
    achievements = relationship("UserAchievement", back_populates="user", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    collections = relationship("UserCollection", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.telegram_id} - {self.username}>"

    @property
    def win_rate(self) -> float:
        """Процент побед"""
        if self.total_battles == 0:
            return 0.0
        return (self.total_wins / self.total_battles) * 100

    def add_coins(self, amount: int) -> int:
        """Добавляет монеты и возвращает новый баланс"""
        self.coins += amount
        return self.coins

    def spend_coins(self, amount: int) -> bool:
        """Тратит монеты, возвращает True если успешно"""
        if self.coins < amount:
            return False
        self.coins -= amount
        return True

    def add_experience(self, exp: int):
        """Добавляет опыт и проверяет левелап"""
        self.experience += exp
        while self.can_level_up():
            self.level_up()

    @staticmethod
    def calculate_exp_for_level(level: int) -> int:
        """Рассчитывает необходимый опыт для уровня"""
        return level ** 2 * 500

    def can_level_up(self) -> bool:
        """Проверяет, может ли игрок повысить уровень"""
        return self.experience >= self.calculate_exp_for_level(self.level + 1)

    def level_up(self):
        """Повышает уровень игрока"""
        self.level += 1
        self.max_energy += 10  # Бонус к энергии за уровень
