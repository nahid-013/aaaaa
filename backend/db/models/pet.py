from sqlalchemy import Column, String, Integer, BigInteger, Float, ForeignKey, Enum, Boolean, DateTime, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base
import enum
from datetime import datetime
from typing import Optional


class PetRarity(str, enum.Enum):
    COMMON = "common"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"
    MYTHIC = "mythic"


class PetElement(str, enum.Enum):
    WATER = "water"
    AIR = "air"
    FIRE = "fire"
    EARTH = "earth"
    ETHER = "ether"


class Pet(Base):
    __tablename__ = "pets"

    # Basic info
    name = Column(String, nullable=False)
    species_id = Column(Integer, ForeignKey("pet_species.id"), nullable=False, index=True)
    element_id = Column(Integer, ForeignKey("elements.id"), nullable=False, index=True)

    # Owner
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Experience and level
    experience = Column(BigInteger, default=0, nullable=False)
    level = Column(Integer, default=1, nullable=False, index=True)

    # Care attributes
    health = Column(Float, default=100.0, nullable=False)
    max_health = Column(Integer, default=100, nullable=False)
    mood = Column(Float, default=100.0, nullable=False)
    satiety = Column(Float, default=100.0, nullable=False)

    # Combat stats
    strength = Column(Integer, default=10, nullable=False)
    stamina = Column(Integer, default=10, nullable=False)  # Выносливость (заменено с endurance)
    speed = Column(Integer, default=10, nullable=False)

    # Energy system
    energy = Column(Integer, default=100, nullable=False)
    max_energy = Column(Integer, default=100, nullable=False)

    # Battle stats
    wins = Column(Integer, default=0, nullable=False)
    losses = Column(Integer, default=0, nullable=False)
    total_battles = Column(Integer, default=0, nullable=False)

    # Breeding
    generation = Column(Integer, default=1, nullable=False)
    can_breed = Column(Boolean, default=True, nullable=False)
    breeding_cooldown = Column(DateTime, nullable=True)
    times_bred = Column(Integer, default=0, nullable=False)
    parent1_id = Column(Integer, ForeignKey("pets.id"), nullable=True)
    parent2_id = Column(Integer, ForeignKey("pets.id"), nullable=True)

    # Last care times
    last_fed = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_played = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_farmed_at = Column(TIMESTAMP, nullable=True)

    # NFT status
    is_nft = Column(Boolean, default=False, nullable=False, index=True)
    nft_address = Column(String, nullable=True)

    # Active status (for squad management)
    is_active = Column(Boolean, default=False, nullable=False, index=True)

    # Total farm earnings
    total_farm_earnings = Column(BigInteger, default=0, nullable=False)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="pets")
    species = relationship("PetSpecies", back_populates="pets")
    element = relationship("Element")
    nft = relationship("NFT", back_populates="pet", uselist=False)

    # Parents
    parent1 = relationship("Pet", remote_side="Pet.id", foreign_keys=[parent1_id], backref="children_as_parent1")
    parent2 = relationship("Pet", remote_side="Pet.id", foreign_keys=[parent2_id], backref="children_as_parent2")

    # Battle relationships
    battle_participations = relationship("BattleParticipant", back_populates="pet")

    # Breeding relationships
    parent1_breedings = relationship(
        "Breeding",
        foreign_keys="Breeding.parent1_id",
        back_populates="parent1"
    )
    parent2_breedings = relationship(
        "Breeding",
        foreign_keys="Breeding.parent2_id",
        back_populates="parent2"
    )
    offspring_breedings = relationship(
        "Breeding",
        foreign_keys="Breeding.offspring_id",
        back_populates="offspring"
    )

    # New relationships for Elementa
    upgrades = relationship("PetUpgrade", back_populates="pet", cascade="all, delete-orphan")
    learned_skills = relationship("PetLearnedSkill", back_populates="pet", cascade="all, delete-orphan")
    active_farming = relationship("ActiveFarming", back_populates="pet")

    @property
    def power_level(self) -> int:
        """Calculate overall power level"""
        base_stats = self.strength + self.stamina + self.speed
        multiplier = 1.0 + (self.generation * 0.1) + (self.level * 0.05)

        # Rarity multiplier from species
        rarity_mult = 1.0
        if self.species:
            rarity_mult = self.species.rarity_multiplier

        return int(base_stats * multiplier * rarity_mult)

    @property
    def win_rate(self) -> float:
        """Процент побед"""
        if self.total_battles == 0:
            return 0.0
        return (self.wins / self.total_battles) * 100

    @property
    def can_battle(self) -> bool:
        """Check if pet is healthy enough to battle"""
        return self.health >= 50 and self.mood >= 30 and self.satiety >= 30 and self.energy >= 20

    @property
    def is_hungry(self) -> bool:
        """Проверка, голоден ли питомец"""
        return self.satiety < 30

    @property
    def is_tired(self) -> bool:
        """Проверка, устал ли питомец"""
        return self.energy < 20

    @property
    def effectiveness_multiplier(self) -> float:
        """Множитель эффективности на основе состояния питомца"""
        satiety_factor = self.satiety / 100
        mood_factor = self.mood / 100
        return (satiety_factor + mood_factor) / 2

    @property
    def pet_type(self) -> Optional[str]:
        """Get pet type from element"""
        if self.element:
            return self.element.name.lower()
        return None

    @property
    def rarity(self) -> Optional[str]:
        """Get rarity from species"""
        if self.species:
            return self.species.rarity
        return None

    def feed(self, food_value: float = 20.0):
        """Кормит питомца"""
        self.satiety = min(100.0, self.satiety + food_value)
        self.last_fed = datetime.utcnow()

    def play(self, mood_value: float = 20.0):
        """Играет с питомцем"""
        self.mood = min(100.0, self.mood + mood_value)
        self.last_played = datetime.utcnow()

    def restore_energy(self, amount: int = 10):
        """Восстанавливает энергию"""
        self.energy = min(self.max_energy, self.energy + amount)

    def consume_energy(self, amount: int) -> bool:
        """Тратит энергию"""
        if self.energy < amount:
            return False
        self.energy -= amount
        return True

    def add_experience(self, exp: int):
        """Добавляет опыт питомцу и проверяет левелап"""
        self.experience += exp
        while self.can_level_up():
            self.level_up()

    @staticmethod
    def calculate_exp_for_level(level: int) -> int:
        """Формула расчета опыта для достижения уровня"""
        return level ** 2 * 100

    def can_level_up(self) -> bool:
        """Проверка, может ли питомец повыситься в уровне"""
        return self.experience >= self.calculate_exp_for_level(self.level + 1)

    def level_up(self) -> bool:
        """Повышает уровень питомца и пересчитывает характеристики"""
        if not self.can_level_up():
            return False

        self.level += 1
        self.recalculate_stats()
        return True

    def recalculate_stats(self):
        """Пересчитывает характеристики питомца на основе уровня, вида и апгрейдов"""
        if not self.species:
            return

        base_stats = self.species.get_stats_at_level(self.level)
        rarity_mult = self.species.rarity_multiplier

        # Базовые характеристики с учетом редкости
        self.strength = int(base_stats["strength"] * rarity_mult)
        self.stamina = int(base_stats["stamina"] * rarity_mult)
        self.max_health = int(base_stats["health"] * rarity_mult)
        self.health = min(self.health, self.max_health)
        self.speed = int(base_stats["speed"] * rarity_mult)

        # Добавляем бонусы от апгрейдов
        for upgrade in self.upgrades:
            if upgrade.stat_type == "strength":
                self.strength += upgrade.upgrade_amount
            elif upgrade.stat_type == "stamina":
                self.stamina += upgrade.upgrade_amount
            elif upgrade.stat_type == "health":
                self.max_health += upgrade.upgrade_amount
            elif upgrade.stat_type == "speed":
                self.speed += upgrade.upgrade_amount

        # NFT бонусы
        if self.is_nft and self.nft:
            self.max_energy += self.nft.max_energy_boost

    def __repr__(self):
        return f"<Pet {self.name} - Lvl {self.level}>"
