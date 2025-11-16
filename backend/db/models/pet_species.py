from sqlalchemy import Column, Integer, String, Text, DECIMAL, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class PetSpecies(Base):
    """Модель видов питомцев (Дракон, Феникс, Голем и т.д.)"""
    __tablename__ = "pet_species"
    __mapper_args__ = {
        'exclude_properties': ['updated_at']
    }

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)

    # Визуальные данные
    image_url = Column(String(255))
    icon_url = Column(String(255))

    # Базовые характеристики вида
    base_strength = Column(Integer, default=10)
    base_stamina = Column(Integer, default=10)
    base_health = Column(Integer, default=100)
    base_speed = Column(Integer, default=10)

    # Рост характеристик при левелапе
    strength_growth = Column(DECIMAL(3, 2), default=1.5)
    stamina_growth = Column(DECIMAL(3, 2), default=1.5)
    health_growth = Column(DECIMAL(3, 2), default=5.0)
    speed_growth = Column(DECIMAL(3, 2), default=1.2)

    # Редкость вида
    rarity = Column(String(20), default="common")  # common, rare, epic, legendary, mythic

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    pets = relationship("Pet", back_populates="species")

    def __repr__(self):
        return f"<PetSpecies {self.name} ({self.rarity})>"

    def calculate_stat_at_level(self, base_stat: int, growth: float, level: int) -> int:
        """
        Рассчитывает характеристику питомца на определенном уровне

        Args:
            base_stat: Базовое значение характеристики
            growth: Коэффициент роста
            level: Уровень питомца

        Returns:
            Значение характеристики на указанном уровне
        """
        return int(base_stat + (level - 1) * growth)

    def get_stats_at_level(self, level: int) -> dict:
        """
        Возвращает все характеристики питомца на указанном уровне

        Args:
            level: Уровень питомца

        Returns:
            Словарь с характеристиками
        """
        return {
            "strength": self.calculate_stat_at_level(
                self.base_strength, float(self.strength_growth), level
            ),
            "stamina": self.calculate_stat_at_level(
                self.base_stamina, float(self.stamina_growth), level
            ),
            "health": self.calculate_stat_at_level(
                self.base_health, float(self.health_growth), level
            ),
            "speed": self.calculate_stat_at_level(
                self.base_speed, float(self.speed_growth), level
            ),
        }

    @property
    def rarity_multiplier(self) -> float:
        """Возвращает множитель редкости для всех характеристик"""
        rarity_multipliers = {
            "common": 1.0,
            "rare": 1.25,
            "epic": 1.5,
            "legendary": 2.0,
            "mythic": 3.0,
        }
        return rarity_multipliers.get(self.rarity, 1.0)
