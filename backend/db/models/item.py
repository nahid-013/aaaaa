from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey, TIMESTAMP, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class Item(Base):
    """Модель предметов в игре"""
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)

    # Тип предмета
    item_type = Column(String(50), nullable=False, index=True)  # food, potion, accessory, case, material
    rarity = Column(String(20), default="common", index=True)  # common, rare, epic, legendary, mythic

    # Эффекты
    effect_type = Column(String(50), nullable=True)  # restore_energy, boost_stat, evolve и т.д.
    effect_value = Column(Integer, default=0)  # Значение эффекта
    effect_duration = Column(Integer, default=0)  # Длительность в минутах (0 = мгновенный)

    # Цена
    buy_price_coins = Column(BigInteger, default=0)
    buy_price_premium = Column(Integer, default=0)
    sell_price_coins = Column(BigInteger, default=0)

    # Метаданные
    icon_url = Column(String(255))
    is_tradeable = Column(Boolean, default=True)
    is_consumable = Column(Boolean, default=True)  # Расходуемый или нет
    max_stack = Column(Integer, default=99)  # Максимум в стаке

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    inventory_entries = relationship("UserInventory", back_populates="item", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Item {self.name} ({self.item_type})>"

    @property
    def is_food(self) -> bool:
        """Проверка, является ли предмет едой"""
        return self.item_type == "food"

    @property
    def is_potion(self) -> bool:
        """Проверка, является ли предмет зельем"""
        return self.item_type == "potion"

    @property
    def rarity_color(self) -> str:
        """Возвращает цвет для редкости"""
        colors = {
            "common": "#CCCCCC",
            "rare": "#4A9EFF",
            "epic": "#9B51E0",
            "legendary": "#FFA500",
            "mythic": "#FF0000",
        }
        return colors.get(self.rarity, "#FFFFFF")


class UserInventory(Base):
    """Модель инвентаря пользователя"""
    __tablename__ = "user_inventory"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    item_id = Column(Integer, ForeignKey("items.id", ondelete="CASCADE"), nullable=False, index=True)

    quantity = Column(Integer, default=1)

    # Метаданные
    acquired_at = Column(TIMESTAMP, server_default=func.now())
    expires_at = Column(TIMESTAMP, nullable=True)  # Для временных предметов

    # Relationships
    user = relationship("User", back_populates="inventory")
    item = relationship("Item", back_populates="inventory_entries")

    def __repr__(self):
        return f"<Inventory User:{self.user_id} Item:{self.item_id} x{self.quantity}>"

    @property
    def is_expired(self) -> bool:
        """Проверка, истек ли срок действия предмета"""
        if not self.expires_at:
            return False
        from datetime import datetime
        return datetime.utcnow() > self.expires_at

    def add_quantity(self, amount: int) -> bool:
        """
        Добавляет количество предметов

        Args:
            amount: Количество для добавления

        Returns:
            True если успешно, False если превышен max_stack
        """
        if self.item and self.quantity + amount > self.item.max_stack:
            return False
        self.quantity += amount
        return True

    def consume(self, amount: int = 1) -> bool:
        """
        Использует предмет

        Args:
            amount: Количество для использования

        Returns:
            True если успешно, False если недостаточно предметов
        """
        if self.quantity < amount:
            return False
        self.quantity -= amount
        return True
