from sqlalchemy import Column, Integer, String, Text, Boolean, DECIMAL, Date, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class Element(Base):
    """Модель стихий питомцев (огонь, вода, земля, воздух, эфир)"""
    __tablename__ = "elements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text)
    icon_url = Column(String(255))

    # Бонусы стихии - против какой стихии сильна/слаба
    strong_against_id = Column(Integer, ForeignKey("elements.id"), nullable=True)
    weak_against_id = Column(Integer, ForeignKey("elements.id"), nullable=True)

    # Сезонные бонусы
    is_season_boosted = Column(Boolean, default=False)
    season_boost_multiplier = Column(DECIMAL(3, 2), default=1.0)
    season_start = Column(Date, nullable=True)
    season_end = Column(Date, nullable=True)

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    strong_against = relationship(
        "Element",
        foreign_keys=[strong_against_id],
        remote_side="Element.id",
        uselist=False,
        backref="strong_against_elements"
    )
    weak_against = relationship(
        "Element",
        foreign_keys=[weak_against_id],
        remote_side="Element.id",
        uselist=False,
        backref="weak_against_elements"
    )

    def __repr__(self):
        return f"<Element {self.name}>"

    @property
    def current_multiplier(self) -> float:
        """Возвращает текущий множитель с учетом сезона"""
        if self.is_season_boosted:
            return float(self.season_boost_multiplier)
        return 1.0

    def get_damage_multiplier_against(self, other_element: "Element") -> float:
        """
        Рассчитывает множитель урона против другой стихии

        Args:
            other_element: Стихия противника

        Returns:
            Множитель урона (1.5 если сильна, 0.75 если слаба, 1.0 иначе)
        """
        if self.strong_against_id == other_element.id:
            return 1.5
        elif self.weak_against_id == other_element.id:
            return 0.75
        return 1.0
