from sqlalchemy import Column, Integer, String, DECIMAL, ForeignKey, TIMESTAMP, Text, BigInteger
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class PetSkill(Base):
    """Модель навыков питомцев"""
    __tablename__ = "pet_skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    element_id = Column(Integer, ForeignKey("elements.id"), nullable=True)

    # Эффекты навыка
    damage_multiplier = Column(DECIMAL(3, 2), default=1.0)  # Множитель урона
    heal_amount = Column(Integer, default=0)  # Количество лечения
    energy_cost = Column(Integer, default=10)  # Стоимость энергии
    cooldown = Column(Integer, default=0)  # Кулдаун (ходы)

    # Требования
    required_level = Column(Integer, default=1)
    required_rarity = Column(String(20), default="common")

    icon_url = Column(String(255))
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    element = relationship("Element", backref="skills")
    learned_by = relationship("PetLearnedSkill", back_populates="skill", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PetSkill {self.name}>"

    @property
    def is_offensive(self) -> bool:
        """Проверка, является ли навык атакующим"""
        return self.damage_multiplier > 1.0

    @property
    def is_defensive(self) -> bool:
        """Проверка, является ли навык защитным/лечащим"""
        return self.heal_amount > 0


class PetLearnedSkill(Base):
    """Модель изученных навыков питомца"""
    __tablename__ = "pet_learned_skills"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("pet_skills.id", ondelete="CASCADE"), nullable=False, index=True)

    # Уровень навыка (опционально для будущего)
    skill_level = Column(Integer, default=1)

    learned_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    pet = relationship("Pet", back_populates="learned_skills")
    skill = relationship("PetSkill", back_populates="learned_by")

    def __repr__(self):
        return f"<LearnedSkill Pet:{self.pet_id} Skill:{self.skill_id}>"


class PetUpgrade(Base):
    """Модель апгрейдов питомца"""
    __tablename__ = "pet_upgrades"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)

    # Что улучшено
    stat_type = Column(String(20), nullable=False)  # strength, stamina, health, speed
    upgrade_amount = Column(Integer, nullable=False)  # Количество прибавки
    upgrade_cost = Column(BigInteger, nullable=False)  # Стоимость апгрейда

    upgraded_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    pet = relationship("Pet", back_populates="upgrades")

    def __repr__(self):
        return f"<PetUpgrade Pet:{self.pet_id} {self.stat_type}+{self.upgrade_amount}>"

    @staticmethod
    def calculate_upgrade_cost(current_value: int, stat_type: str) -> int:
        """
        Рассчитывает стоимость апгрейда характеристики

        Args:
            current_value: Текущее значение характеристики
            stat_type: Тип характеристики

        Returns:
            Стоимость апгрейда
        """
        base_costs = {
            "strength": 100,
            "stamina": 100,
            "health": 150,
            "speed": 120,
        }
        base_cost = base_costs.get(stat_type, 100)

        # Экспоненциальный рост стоимости
        return int(base_cost * (1.5 ** (current_value // 10)))
